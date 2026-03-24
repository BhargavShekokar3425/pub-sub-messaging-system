#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <poll.h>
#include <pthread.h>
#include <time.h>

#define PORT 5000
#define MAX_CLIENTS 10
#define BUFFER_SIZE 256
#define MAX_TOPICS 3

// Topic list
enum topics { SPORTS = 0, TECHNOLOGY = 1, WEATHER = 2 };
const char *topic_names[] = { "sports", "technology", "weather" };

// Subscriber structure
struct subscriber {
    int socket;
    char name[20];
    int subscribed_topics[MAX_TOPICS];  // 1 if subscribed, 0 otherwise
};

// Publisher structure
struct publisher {
    int socket;
    char name[20];
    int allowed_topics[MAX_TOPICS];  // 1 if allowed, 0 otherwise
};

// Global data
struct subscriber subscribers[3];
struct publisher publishers[2];
int num_subscribers = 0;
int num_publishers = 0;
pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

void initialize_subscriptions() {
    // SUB1: subscribed to sports and weather
    strcpy(subscribers[0].name, "SUB1");
    subscribers[0].subscribed_topics[SPORTS] = 1;
    subscribers[0].subscribed_topics[TECHNOLOGY] = 0;
    subscribers[0].subscribed_topics[WEATHER] = 1;
    
    // SUB2: subscribed to technology
    strcpy(subscribers[1].name, "SUB2");
    subscribers[1].subscribed_topics[SPORTS] = 0;
    subscribers[1].subscribed_topics[TECHNOLOGY] = 1;
    subscribers[1].subscribed_topics[WEATHER] = 0;
    
    // SUB3: subscribed to sports and technology
    strcpy(subscribers[2].name, "SUB3");
    subscribers[2].subscribed_topics[SPORTS] = 1;
    subscribers[2].subscribed_topics[TECHNOLOGY] = 1;
    subscribers[2].subscribed_topics[WEATHER] = 0;
}

void initialize_publishers() {
    // PUB1: allowed to publish to sports and weather
    strcpy(publishers[0].name, "PUB1");
    publishers[0].allowed_topics[SPORTS] = 1;
    publishers[0].allowed_topics[TECHNOLOGY] = 0;
    publishers[0].allowed_topics[WEATHER] = 1;
    
    // PUB2: allowed to publish to technology
    strcpy(publishers[1].name, "PUB2");
    publishers[1].allowed_topics[SPORTS] = 0;
    publishers[1].allowed_topics[TECHNOLOGY] = 1;
    publishers[1].allowed_topics[WEATHER] = 0;
}

int get_topic_index(const char *topic) {
    for (int i = 0; i < MAX_TOPICS; i++) {
        if (strcmp(topic, topic_names[i]) == 0)
            return i;
    }
    return -1;
}

void forward_message(const char *topic, const char *message) {
    int topic_idx = get_topic_index(topic);
    if (topic_idx == -1) return;
    
    // Forward to all subscribed subscribers
    for (int i = 0; i < 3; i++) {
        if (subscribers[i].socket != -1 && subscribers[i].subscribed_topics[topic_idx]) {
            char forward_msg[BUFFER_SIZE];
            snprintf(forward_msg, BUFFER_SIZE, "%s:%s\n", topic, message);
            
            if (send(subscribers[i].socket, forward_msg, strlen(forward_msg), 0) == -1) {
                perror("send");
                close(subscribers[i].socket);
                subscribers[i].socket = -1;
            } else {
                printf("[BROKER] Forwarded to %s: %s", subscribers[i].name, forward_msg);
            }
        }
    }
}

void handle_client(int client_socket, struct sockaddr_in client_addr) {
    char buffer[BUFFER_SIZE];
    char client_type[20], client_name[20];
    
    // Receive client type and name
    int n = recv(client_socket, buffer, BUFFER_SIZE - 1, 0);
    if (n <= 0) {
        close(client_socket);
        return;
    }
    
    buffer[n] = '\0';
    sscanf(buffer, "%s %s", client_type, client_name);
    
    if (strcmp(client_type, "PUBLISHER") == 0) {
        // Register publisher
        for (int i = 0; i < 2; i++) {
            if (publishers[i].socket == 0) {
                publishers[i].socket = client_socket;
                strcpy(publishers[i].name, client_name);
                num_publishers++;
                printf("[BROKER] Publisher %s connected (Socket: %d)\n", client_name, client_socket);
                
                // Send confirmation
                char response[BUFFER_SIZE];
                snprintf(response, BUFFER_SIZE, "REGISTERED_PUBLISHER %s\n", client_name);
                send(client_socket, response, strlen(response), 0);
                break;
            }
        }
    } else if (strcmp(client_type, "SUBSCRIBER") == 0) {
        // Register subscriber
        int sub_idx = -1;
        for (int i = 0; i < 3; i++) {
            if (strcmp(subscribers[i].name, client_name) == 0) {
                sub_idx = i;
                break;
            }
        }
        
        if (sub_idx != -1) {
            subscribers[sub_idx].socket = client_socket;
            num_subscribers++;
            printf("[BROKER] Subscriber %s connected (Socket: %d)\n", client_name, client_socket);
            
            // Send subscription info
            char response[BUFFER_SIZE];
            snprintf(response, BUFFER_SIZE, "REGISTERED_SUBSCRIBER %s\n", client_name);
            send(client_socket, response, strlen(response), 0);
        }
    }
}

int main() {
    int server_socket, client_socket;
    struct sockaddr_in server_addr, client_addr;
    socklen_t client_len;
    struct pollfd fds[MAX_CLIENTS];
    int num_fds = 0;
    char buffer[BUFFER_SIZE];
    
    // Initialize subscriptions and publishers
    initialize_subscriptions();
    initialize_publishers();
    
    // Initialize subscriber sockets to -1
    for (int i = 0; i < 3; i++)
        subscribers[i].socket = -1;
    
    for (int i = 0; i < 2; i++)
        publishers[i].socket = 0;
    
    // Create server socket
    server_socket = socket(AF_INET, SOCK_STREAM, 0);
    if (server_socket == -1) {
        perror("socket");
        exit(EXIT_FAILURE);
    }
    
    // Set socket options
    int opt = 1;
    if (setsockopt(server_socket, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt)) == -1) {
        perror("setsockopt");
        exit(EXIT_FAILURE);
    }
    
    // Bind socket
    server_addr.sin_family = AF_INET;
    server_addr.sin_addr.s_addr = htonl(INADDR_ANY);
    server_addr.sin_port = htons(PORT);
    
    if (bind(server_socket, (struct sockaddr *)&server_addr, sizeof(server_addr)) == -1) {
        perror("bind");
        exit(EXIT_FAILURE);
    }
    
    // Listen
    if (listen(server_socket, MAX_CLIENTS) == -1) {
        perror("listen");
        exit(EXIT_FAILURE);
    }
    
    printf("[BROKER] Server started on port %d\n", PORT);
    printf("[BROKER] Waiting for connections...\n");
    
    // Add server socket to poll
    fds[0].fd = server_socket;
    fds[0].events = POLLIN;
    num_fds = 1;
    
    while (1) {
        int poll_count = poll(fds, num_fds, -1);
        
        if (poll_count == -1) {
            perror("poll");
            break;
        }
        
        // Check for new connections on server socket
        if (fds[0].revents & POLLIN) {
            client_len = sizeof(client_addr);
            client_socket = accept(server_socket, (struct sockaddr *)&client_addr, &client_len);
            
            if (client_socket == -1) {
                perror("accept");
                continue;
            }
            
            // Add to poll array
            if (num_fds < MAX_CLIENTS) {
                fds[num_fds].fd = client_socket;
                fds[num_fds].events = POLLIN;
                num_fds++;
                
                // Handle initial client registration
                int n = recv(client_socket, buffer, BUFFER_SIZE - 1, 0);
                if (n > 0) {
                    buffer[n] = '\0';
                    
                    char client_type[20], client_name[20];
                    sscanf(buffer, "%s %s", client_type, client_name);
                    
                    if (strcmp(client_type, "PUBLISHER") == 0) {
                        // Find matching publisher
                        int pub_idx = -1;
                        if (strcmp(client_name, "PUB1") == 0) pub_idx = 0;
                        else if (strcmp(client_name, "PUB2") == 0) pub_idx = 1;
                        
                        if (pub_idx != -1) {
                            publishers[pub_idx].socket = client_socket;
                            printf("[BROKER] %s connected\n", client_name);
                            send(client_socket, "REGISTERED\n", 11, 0);
                        }
                    } else if (strcmp(client_type, "SUBSCRIBER") == 0) {
                        // Find matching subscriber
                        int sub_idx = -1;
                        for (int i = 0; i < 3; i++) {
                            if (strcmp(subscribers[i].name, client_name) == 0) {
                                sub_idx = i;
                                break;
                            }
                        }
                        
                        if (sub_idx != -1) {
                            subscribers[sub_idx].socket = client_socket;
                            printf("[BROKER] %s connected\n", client_name);
                            send(client_socket, "REGISTERED\n", 11, 0);
                        }
                    }
                }
            }
        }
        
        // Check for messages from connected clients
        for (int i = 1; i < num_fds; i++) {
            if (fds[i].revents & POLLIN) {
                int n = recv(fds[i].fd, buffer, BUFFER_SIZE - 1, 0);
                
                if (n <= 0) {
                    // Connection closed
                    printf("[BROKER] Client disconnected (Socket: %d)\n", fds[i].fd);
                    
                    // Mark in arrays
                    for (int j = 0; j < 2; j++) {
                        if (publishers[j].socket == fds[i].fd)
                            publishers[j].socket = 0;
                    }
                    for (int j = 0; j < 3; j++) {
                        if (subscribers[j].socket == fds[i].fd)
                            subscribers[j].socket = -1;
                    }
                    
                    close(fds[i].fd);
                    // Remove from poll
                    for (int j = i; j < num_fds - 1; j++) {
                        fds[j] = fds[j + 1];
                    }
                    num_fds--;
                    i--;
                } else {
                    buffer[n] = '\0';
                    
                    // Parse message: PUBLISHER_NAME:TOPIC:MESSAGE
                    char pub_name[20], topic[20], message[100];
                    sscanf(buffer, "%[^:]:%[^:]:%[^\n]", pub_name, topic, message);
                    
                    // Verify publisher and permissions
                    int pub_idx = -1;
                    if (strcmp(pub_name, "PUB1") == 0) pub_idx = 0;
                    else if (strcmp(pub_name, "PUB2") == 0) pub_idx = 1;
                    
                    if (pub_idx != -1) {
                        int topic_idx = get_topic_index(topic);
                        if (topic_idx != -1 && publishers[pub_idx].allowed_topics[topic_idx]) {
                            printf("[BROKER] Received from %s: %s:%s\n", pub_name, topic, message);
                            forward_message(topic, message);
                        } else {
                            printf("[BROKER] Unauthorized publish attempt from %s on topic %s\n", pub_name, topic);
                        }
                    }
                }
            }
        }
    }
    
    close(server_socket);
    return 0;
}
