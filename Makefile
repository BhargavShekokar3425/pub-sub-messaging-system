# Makefile for Pub-Sub Messaging System
# Provides compilation targets for broker, publishers, and subscribers

CC = gcc
CFLAGS = -Wall -Wextra -pthread -std=c99
TARGETS = broker_server publisher subscriber

# Default target
all: $(TARGETS)

# Broker Server
broker_server: broker_server.c
	$(CC) $(CFLAGS) -o broker_server broker_server.c

# Publishers
publisher: publisher.c
	$(CC) $(CFLAGS) -o publisher publisher.c

# Subscribers
subscriber: subscriber.c
	$(CC) $(CFLAGS) -o subscriber subscriber.c

# Clean build artifacts
clean:
	rm -f $(TARGETS)
	rm -f *.o

# Phony targets
.PHONY: all clean help run-broker stop-broker

# Help target
help:
	@echo "Pub-Sub Messaging System - Makefile"
	@echo ""
	@echo "Available targets:"
	@echo "  make              - Compile all programs (broker, publisher, subscriber)"
	@echo "  make broker_server - Compile broker server only"
	@echo "  make publisher    - Compile publisher only"
	@echo "  make subscriber   - Compile subscriber only"
	@echo "  make clean        - Remove compiled binaries"
	@echo "  make help         - Show this help message"
	@echo ""
	@echo "Running the system:"
	@echo "  1. Start broker:     ./broker_server"
	@echo "  2. Start subscribers: ./subscriber SUB1  (open 3 terminals)"
	@echo "                        ./subscriber SUB2"
	@echo "                        ./subscriber SUB3"
	@echo "  3. Start publishers:  ./publisher PUB1   (open 2 terminals)"
	@echo "                        ./publisher PUB2"
	@echo "  4. (Optional) Run visualizer: python3 visualizer.py"

# Check if required tools are installed
check:
	@echo "Checking for required tools..."
	@which gcc > /dev/null && echo "✓ gcc found" || echo "✗ gcc not found"
	@which python3 > /dev/null && echo "✓ python3 found" || echo "✗ python3 not found"
	@echo "Ready to compile!"

# Verbose compilation
verbose: CC += -v
verbose: all

# Debug build with symbols
debug: CFLAGS += -g -O0
debug: all

# Optimized build
release: CFLAGS += -O2
release: all
