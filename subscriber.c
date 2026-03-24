#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/socket.h>

#define BROKER_PORT 5000
#define BROKER_IP "127.0.0.1"
#define BUFFER_SIZE 256

int main(int argc, char *argv[]) {
    if (argc != 2) {
        fprintf(stderr, "Usage: %s <SUB1|SUB2|SUB3>\n", argv[0]);
        exit(EXIT_FAILURE);
    }
    
    char *sub_name = argv[1];
    if (strcmp(sub_name, "SUB1") != 0 && 
        strcmp(sub_name, "SUB2") != 0 && 
        strcmp(sub_name, "SUB3") != 0) {
        fprintf(stderr, "Invalid subscriber name. Use SUB1, SUB2, or SUB3\n");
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
    
    printf("[%s] Connecting to broker at %s:%d...\n", sub_name, BROKER_IP, BROKER_PORT);
    
    if (connect(sock, (struct sockaddr *)&broker_addr, sizeof(broker_addr)) == -1) {
        perror("connect");
        close(sock);
        exit(EXIT_FAILURE);
    }
    
    printf("[%s] Connected to broker\n", sub_name);
    
    // Send registration message
    char register_msg[BUFFER_SIZE];
    snprintf(register_msg, BUFFER_SIZE, "SUBSCRIBER %s\n", sub_name);
    send(sock, register_msg, strlen(register_msg), 0);
    
    // Receive confirmation
    char buffer[BUFFER_SIZE];
    int n = recv(sock, buffer, BUFFER_SIZE - 1, 0);
    if (n > 0) {
        buffer[n] = '\0';
        printf("[%s] Broker response: %s", sub_name, buffer);
    }
    
    // Display subscription info
    printf("[%s] Subscriptions:\n", sub_name);
    if (strcmp(sub_name, "SUB1") == 0) {
        printf("  - sports\n");
        printf("  - weather\n");
    } else if (strcmp(sub_name, "SUB2") == 0) {
        printf("  - technology\n");
    } else if (strcmp(sub_name, "SUB3") == 0) {
        printf("  - sports\n");
        printf("  - technology\n");
    }
    
    printf("[%s] Waiting for messages...\n\n", sub_name);
    
    // Receiving loop
    while (1) {
        int n = recv(sock, buffer, BUFFER_SIZE - 1, 0);
        
        if (n <= 0) {
            printf("[%s] Connection closed by broker\n", sub_name);
            break;
        }
        
        buffer[n] = '\0';
        printf("[%s] RECEIVED: %s", sub_name, buffer);
        fflush(stdout);
    }
    
    close(sock);
    return 0;
}
