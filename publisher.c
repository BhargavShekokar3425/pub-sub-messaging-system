#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>
#include <time.h>

#define BROKER_PORT 5000
#define BROKER_IP "127.0.0.1"
#define BUFFER_SIZE 256

void send_message(int sock, const char *pub_name, const char *topic, const char *message) {
    char buffer[BUFFER_SIZE];
    snprintf(buffer, BUFFER_SIZE, "%s:%s:%s\n", pub_name, topic, message);
    
    if (send(sock, buffer, strlen(buffer), 0) == -1) {
        perror("send");
        close(sock);
        exit(EXIT_FAILURE);
    }
    
    printf("[%s] Published to %s: %s\n", pub_name, topic, message);
}

int main(int argc, char *argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <PUB1|PUB2>\n", argv[0]);
        exit(EXIT_FAILURE);
    }
    
    char *pub_name = argv[1];
    if (strcmp(pub_name, "PUB1") != 0 && strcmp(pub_name, "PUB2") != 0) {
        fprintf(stderr, "Invalid publisher name. Use PUB1 or PUB2\n");
        exit(EXIT_FAILURE);
    }
    
    // Create socket
    int sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock == -1) {
        perror("socket");
        exit(EXIT_FAILURE);
    }
    
    // Connect to broker
    struct sockaddr_in broker_addr;
    broker_addr.sin_family = AF_INET;
    broker_addr.sin_port = htons(BROKER_PORT);
    inet_pton(AF_INET, BROKER_IP, &broker_addr.sin_addr);
    
    printf("[%s] Connecting to broker at %s:%d...\n", pub_name, BROKER_IP, BROKER_PORT);
    
    if (connect(sock, (struct sockaddr *)&broker_addr, sizeof(broker_addr)) == -1) {
        perror("connect");
        close(sock);
        exit(EXIT_FAILURE);
    }
    
    printf("[%s] Connected to broker\n", pub_name);
    
    // Send registration message
    char register_msg[BUFFER_SIZE];
    snprintf(register_msg, BUFFER_SIZE, "PUBLISHER %s\n", pub_name);
    send(sock, register_msg, strlen(register_msg), 0);
    
    // Receive confirmation
    char buffer[BUFFER_SIZE];
    int n = recv(sock, buffer, BUFFER_SIZE - 1, 0);
    if (n > 0) {
        buffer[n] = '\0';
        printf("[%s] Broker response: %s", pub_name, buffer);
    }
    
    // Initial delay - PUB1 starts immediately, PUB2 waits 5 seconds
    if (strcmp(pub_name, "PUB2") == 0) {
        printf("[%s] Waiting for initial delay...\n", pub_name);
        sleep(5);
    }
    
    // Publishing loop
    int message_count = 0;
    while (1) {
        if (strcmp(pub_name, "PUB1") == 0) {
            // PUB1 publishes sports and weather
            send_message(sock, pub_name, "sports", "vkohli");
            sleep(2);  // Small delay between topics
            send_message(sock, pub_name, "weather", "rainy");
        } else if (strcmp(pub_name, "PUB2") == 0) {
            // PUB2 publishes technology
            send_message(sock, pub_name, "technology", "cricket");
        }
        
        message_count++;
        printf("[%s] Message #%d sent. Waiting 5 seconds...\n", pub_name, message_count);
        sleep(5);  // Wait 5 seconds before next message
    }
    
    close(sock);
    return 0;
}
