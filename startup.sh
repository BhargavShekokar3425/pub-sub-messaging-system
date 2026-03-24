# startup.sh - Quick startup script for Pub-Sub Messaging System
# Usage: ./startup.sh [broker|subs|pubs|all|visualizer|clean]

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Function to compile all programs
compile_all() {
    print_info "Compiling all programs..."
    
    if ! command -v gcc &> /dev/null; then
        print_error "gcc not found. Please install gcc."
        exit 1
    fi
    
    print_info "Compiling broker_server..."
    gcc -Wall -Wextra -pthread -std=c99 -o broker_server broker_server.c
    print_success "broker_server compiled"
    
    print_info "Compiling publisher..."
    gcc -Wall -Wextra -std=c99 -o publisher publisher.c
    print_success "publisher compiled"
    
    print_info "Compiling subscriber..."
    gcc -Wall -Wextra -std=c99 -o subscriber subscriber.c
    print_success "subscriber compiled"
    
    print_success "All programs compiled successfully!"
}

# Function to run broker
run_broker() {
    print_info "Starting Broker Server on port 5000..."
    print_warning "Press Ctrl+C to stop the broker"
    echo ""
    
    if [ ! -f broker_server ]; then
        print_error "broker_server not found. Compiling first..."
        compile_all
    fi
    
    ./broker_server
}

# Function to run subscribers
run_subscribers() {
    print_info "Starting Subscribers (SUB1, SUB2, SUB3)..."
    print_warning "This requires 3 separate terminal windows/tabs"
    echo ""
    print_info "You can run the following commands in separate terminals:"
    echo ""
    echo -e "${YELLOW}Terminal 1:${NC} ./subscriber SUB1"
    echo -e "${YELLOW}Terminal 2:${NC} ./subscriber SUB2"
    echo -e "${YELLOW}Terminal 3:${NC} ./subscriber SUB3"
    echo ""
    
    if [ ! -f subscriber ]; then
        print_error "subscriber not found. Compiling first..."
        compile_all
    fi
    
    print_warning "Starting in tmux would require: tmux new-session -d -s subs -c '$(pwd)'"
    print_warning "Running SUB1 in this window..."
    ./subscriber SUB1
}

# Function to run publishers
run_publishers() {
    print_info "Starting Publishers (PUB1, PUB2)..."
    print_warning "This requires 2 separate terminal windows/tabs"
    echo ""
    print_info "You can run the following commands in separate terminals:"
    echo ""
    echo -e "${YELLOW}Terminal 1:${NC} ./publisher PUB1"
    echo -e "${YELLOW}Terminal 2:${NC} ./publisher PUB2"
    echo ""
    
    if [ ! -f publisher ]; then
        print_error "publisher not found. Compiling first..."
        compile_all
    fi
    
    print_warning "Running PUB1 in this window..."
    ./publisher PUB1
}

# Function to run visualizer
run_visualizer() {
    print_info "Starting Tkinter Visualizer..."
    
    if ! command -v python3 &> /dev/null; then
        print_error "python3 not found. Please install Python 3."
        exit 1
    fi
    
    if [ ! -f visualizer.py ]; then
        print_error "visualizer.py not found"
        exit 1
    fi
    
    python3 visualizer.py
}

# Function to show help
show_help() {
    cat << EOF
${BLUE}Pub-Sub Messaging System - Startup Script${NC}

Usage: ./startup.sh [COMMAND]

Commands:
    broker              Start the broker server
    subs                Show instructions for starting subscribers
    pubs                Show instructions for starting publishers
    visualizer          Start the Tkinter visualizer
    all                 Compile all programs
    make                Compile using Makefile (requires make)
    clean               Remove compiled binaries
    help                Show this help message

Examples:
    ./startup.sh all                # Compile all programs
    ./startup.sh broker             # Start broker
    ./startup.sh visualizer         # Start visualizer
    ./startup.sh clean              # Clean build artifacts

Quick Start Guide:
    1. ./startup.sh all             # Compile everything
    2. ./startup.sh broker          # Start broker (Terminal 1)
    3. ./startup.sh subs            # See how to start subscribers
       (In separate terminals)
    4. ./startup.sh pubs            # See how to start publishers
       (In separate terminals)
    5. ./startup.sh visualizer      # Start visualizer (Optional)

EOF
}

# Function to clean
clean_build() {
    print_info "Cleaning build artifacts..."
    rm -f broker_server publisher subscriber *.o
    print_success "Clean complete"
}

# Main script logic
case "${1:-help}" in
    broker)
        run_broker
        ;;
    subs)
        run_subscribers
        ;;
    pubs)
        run_publishers
        ;;
    all)
        compile_all
        ;;
    visualizer)
        run_visualizer
        ;;
    make)
        print_info "Using Makefile to compile..."
        if command -v make &> /dev/null; then
            make
            print_success "Compilation complete"
        else
            print_error "make not found. Using gcc instead..."
            compile_all
        fi
        ;;
    clean)
        clean_build
        ;;
    help)
        show_help
        ;;
    *)
        print_error "Unknown command: $1"
        echo ""
        show_help
        exit 1
        ;;
esac
