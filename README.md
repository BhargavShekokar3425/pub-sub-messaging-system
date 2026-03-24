# 🚀 Publisher-Subscriber Messaging System

A complete implementation of a **Publisher-Subscriber (Pub-Sub) messaging system** in C using TCP socket programming, with a Python visualizer and comprehensive technical documentation.

---

## 📌 Quick Overview

This project demonstrates a distributed messaging system where:
- **Brokers** manage message routing based on topic subscriptions  
- **Publishers** send messages to specific topics
- **Subscribers** receive messages for topics they're subscribed to

| Component | Files | Purpose |
|-----------|-------|---------|
| **Broker** | `broker_server.c` | Listens on port 5000, routes messages using `poll()` |
| **Publishers** | `publisher.c` | PUB1 (sports, weather), PUB2 (technology) |
| **Subscribers** | `subscriber.c` | SUB1, SUB2, SUB3 receive based on subscriptions |
| **Visualizer** | `visualizer.py` | Tkinter GUI for real-time monitoring |

---

##🎯 Topic Subscriptions & Permissions

### Publisher → Topic Permissions
```
PUB1:  sports ✓, weather ✓, technology ✗
PUB2:  sports ✗, weather ✗, technology ✓
```

### Subscriber ← Topic Subscriptions
```
SUB1:  receives sports ✓, weather ✓, technology ✗
SUB2:  receives sports ✗, weather ✗, technology ✓
SUB3:  receives sports ✓, weather ✗, technology ✓
```

---

## 🛠️ Prerequisites & Installation

### Check Your System

**Linux/macOS:**
```bash
gcc --version          # C compiler (required)
python3 --version      # Python 3 (for visualizer)
```

### Install Missing Tools

**Linux (Ubuntu/Debian):**
```bash
sudo apt update && sudo apt install build-essential python3 python3-tk
```

**macOS:**
```bash
brew install gcc python3
```

**Windows:**  
- Download MinGW: https://github.com/msys2/msys2/wiki
- Or use Windows Subsystem for Linux (WSL)

---

## 🔨 Compilation

### Option 1: Using Makefile (Recommended)
```bash
make              # Compile all
make clean        # Clean
```

### Option 2: Using Startup Scripts

**Linux/macOS:**
```bash
chmod +x startup.sh && ./startup.sh all
```

**Windows:**
```bash
startup.bat all
```

### Option 3: Manual Compilation

**Linux/macOS:**
```bash
gcc -Wall -Wextra -pthread -std=c99 -o broker_server broker_server.c
gcc -Wall -Wextra -std=c99 -o publisher publisher.c
gcc -Wall -Wextra -std=c99 -o subscriber subscriber.c
```

**Windows (MinGW):**
```bash
gcc -Wall -Wextra -pthread -std=c99 -o broker_server.exe broker_server.c
gcc -Wall -Wextra -std=c99 -o publisher.exe publisher.c
gcc -Wall -Wextra -std=c99 -o subscriber.exe subscriber.c
```

---

## ▶️ Running the System

**Important:** Each component must run in its own terminal/command prompt.

### Step 1️⃣: Start Broker (Terminal 1)

**Linux/macOS:**
```bash
./broker_server
```

**Windows:**
```bash
broker_server.exe
```

✓ **Expected:**
```
[BROKER] Server started on port 5000
[BROKER] Waiting for connections...
```

---

### Step 2️⃣: Start Subscribers (Terminals 2, 3, 4)

**Linux/macOS:**
```bash
./subscriber SUB1      # Terminal 2
./subscriber SUB2      # Terminal 3
./subscriber SUB3      # Terminal 4
```

**Windows:**
```bash
subscriber.exe SUB1
subscriber.exe SUB2
subscriber.exe SUB3
```

✓ **Expected (each):**
```
[SUB1] Connected to broker
[SUB1] Subscriptions:
  - sports
  - weather
[SUB1] Waiting for messages...
```

---

### Step 3️⃣: Start Publishers (Terminals 5, 6)

**Linux/macOS:**
```bash
./publisher PUB1       # Terminal 5
./publisher PUB2       # Terminal 6
```

**Windows:**
```bash
publisher.exe PUB1
publisher.exe PUB2
```

✓ **Expected (PUB1):**
```
[PUB1] Connected to broker
[PUB1] Published to sports: vkohli
[PUB1] Published to weather: rainy
[PUB1] Message #1 sent. Waiting 5 seconds...
```

---

### Step 4️⃣: Start Visualizer (Optional, Terminal 7)

**Linux/macOS:**
```bash
python3 visualizer.py
```

**Windows:**
```bash
python visualizer.py
```

---

## 📊 Message Formats

### Publish Message (Publisher → Broker)
```
Format: <PUBLISHER>:<TOPIC>:<MESSAGE>

Examples:
PUB1:sports:vkohli
PUB1:weather:rainy
PUB2:technology:cricket
```

### Receive Message (Broker → Subscriber)
```
Format: <TOPIC>:<MESSAGE>

Examples:
sports:vkohli
weather:rainy
technology:cricket
```

---

## ⏰ Publishing Schedule

| Time | Publisher | Topic | Message | Sends To |
|------|-----------|-------|---------|----------|
| 0s | PUB1 | sports | vkohli | SUB1, SUB3 |
| 2s | PUB1 | weather | rainy | SUB1 |
| 5s | PUB2 | technology | cricket | SUB2, SUB3 |
| 10s+ | (cycle repeats) | | | |

---

## 🔄 Example: Message Flow

**When PUB1 publishes "vkohli" to sports:**
1. Broker receives: `PUB1:sports:vkohli`
2. Validates: PUB1 can publish to sports ✓
3. Finds subscribers to sports: SUB1 ✓, SUB3 ✓
4. Sends `sports:vkohli` to SUB1 and SUB3
5. Logs the transaction

---

## 📁 Project Files

```
pub-sub-messaging-system/
├── broker_server.c       (385 lines)
├── publisher.c           (90 lines)
├── subscriber.c          (110 lines)
├── visualizer.py         (350+ lines)
├── Makefile
├── startup.sh            (Unix/Linux/macOS)
├── startup.bat           (Windows)
├── README.md             (This file)
└── report.pdf            (26-page technical documentation)
```

---

## ✅ Verification Checklist

- [ ] Broker shows "Server started on port 5000"
- [ ] All 3 subscribers connect successfully
- [ ] Both publishers connect successfully
- [ ] Messages appear every 5 seconds
- [ ] SUB1 receives sports + weather only
- [ ] SUB2 receives technology only
- [ ] SUB3 receives sports + technology only

---

## 🐛 Troubleshooting

### "Connection refused"
Ensure broker is running in Terminal 1

### "Port 5000 already in use"

**Linux/macOS:**
```bash
lsof -i :5000 && kill -9 <PID>
```

**Windows:**
```bash
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### "gcc not found"

**Linux:**
```bash
sudo apt install build-essential
```

**macOS:**
```bash
brew install gcc
```

### "python3 not found"
Download from https://www.python.org/downloads/

### "Visualizer won't start"

**Linux:**
```bash
sudo apt install python3-tk
```

**macOS:**
```bash
brew install python3@3.x
```

---

## 🎨 Architecture

```
        BROKER SERVER (port 5000)
              │
    ┌─────────┼─────────┐
    ▼         ▼         ▼
  SUB1      SUB2      SUB3
 sports,   tech     sports,
 weather   only       tech

    ▲         ▲         ▲
    │         │         │
    └─────────┼─────────┘
            │
    ┌───────┴───────┐
    ▼               ▼
   PUB1            PUB2
sports,          tech
weather          only
```

---

## 💡 Key Features

✅ TCP Socket Programming - Persistent connections  
✅ poll() Concurrency - Non-blocking multiplexed I/O  
✅ Message Routing - Topic-based distribution  
✅ Access Control - Publisher permission validation  
✅ Real-time Visualization - Tkinter GUI monitoring  
✅ Multi-Platform - Linux, macOS, Windows support  
✅ Complete Documentation - This README + report.pdf  

---

## 📖 For More Details

See **report.pdf** for comprehensive technical documentation including:
- Detailed architecture diagrams
- Connection lifecycle flows
- Message processing pipeline
- Concurrency model explanation
- Error handling strategies
- Performance analysis

---

## 📝 License

Educational purposes only.

---

**Last Updated:** March 2026 | **Status:** Complete

### Components

1. **Broker Server** (`broker_server.c`)
   - Acts as the central intermediary between publishers and subscribers
   - Uses `poll()` system call for concurrent client handling
   - Manages subscriptions and enforces publishing permissions
   - Forwards messages to appropriate subscribers based on topics

2. **Publishers** (`publisher.c`)
   - Two publishers: **PUB1** and **PUB2**
   - Send messages at 5-second intervals alternately
   - Maintain persistent TCP connections with the broker
   - Cannot receive messages from the broker

3. **Subscribers** (`subscriber.c`)
   - Three subscribers: **SUB1**, **SUB2**, and **SUB3**
   - Receive messages based on their subscriptions
   - Maintain persistent TCP connections with the broker
   - Cannot publish messages

4. **Visualizer** (`visualizer.py`)
   - Tkinter-based GUI to visualize the Pub-Sub system
   - Shows real-time message flow and logging

### Topics and Subscriptions

#### Available Topics
- `sports`
- `technology`
- `weather`

#### Subscription Mapping
| Subscriber | Subscribed Topics |
|-----------|------------------|
| SUB1 | sports, weather |
| SUB2 | technology |
| SUB3 | sports, technology |

#### Publishing Permissions
| Publisher | Allowed Topics |
|----------|--------------|
| PUB1 | sports, weather |
| PUB2 | technology |

### Message Flow

#### Publishers to Broker
- **Format**: `PUBLISHER_NAME:TOPIC:MESSAGE_CONTENT`
- **Example**: `PUB1:sports:vkohli`

#### Broker to Subscribers
- **Format**: `TOPIC:MESSAGE_CONTENT`
- **Example**: `sports:vkohli`

### Message Publishing Schedule

Publishers alternate sending messages every 5 seconds:

1. **Second 0**: PUB1 publishes to `sports` → message: `"vkohli"`
2. **Second 2**: PUB1 publishes to `weather` → message: `"rainy"`
3. **Second 5**: PUB2 publishes to `technology` → message: `"cricket"`
4. **Second 10**: PUB1 publishes to `sports` → message: `"vkohli"`
5. ... (cycle repeats)

## Installation & Compilation

### Prerequisites
- **C Compiler**: `gcc` or `clang`
- **Make**: (optional, for using Makefile)
- **Python 3.x**: (for running the visualizer)
- **Operating System**: Linux/Unix-based system (macOS or Linux)

### On Windows (using WSL/Git Bash/MinGW)

#### Option 1: Using Makefile

```bash
# Compile all programs
make

# Or compile individually
make broker
make publishers
make subscribers
```

#### Option 2: Manual Compilation

```bash
# Compile Broker Server
gcc -o broker_server broker_server.c -pthread

# Compile Publishers
gcc -o publisher publisher.c

# Compile Subscribers
gcc -o subscriber subscriber.c
```

### Note for Windows Users
If you're on Windows and don't have a Unix environment:
1. Install **WSL (Windows Subsystem for Linux)** or use **Git Bash**
2. Or use **MinGW** with the appropriate compilation commands
3. The visualizer requires Python 3.x (use `python -m pip install tkinter` if needed)

## Running the System

### Step 1: Start the Broker Server

**Linux/macOS**:
```bash
./broker_server
```

**Windows** (with MinGW/WSL):
```bash
broker_server.exe
# or if using WSL/Git Bash
./broker_server.exe
```

**Expected Output**:
```
[BROKER] Server started on port 5000
[BROKER] Waiting for connections...
```

### Step 2: Start the Subscribers

Open **three separate terminals** (one for each subscriber) and run:

**Linux/macOS - Terminal 2 (SUB1)**:
```bash
./subscriber SUB1
```

**Linux/macOS - Terminal 3 (SUB2)**:
```bash
./subscriber SUB2
```

**Linux/macOS - Terminal 4 (SUB3)**:
```bash
./subscriber SUB3
```

**Windows - Terminal 2 (SUB1)**:
```bash
subscriber.exe SUB1
```

**Windows - Terminal 3 (SUB2)**:
```bash
subscriber.exe SUB2
```

**Windows - Terminal 4 (SUB3)**:
```bash
subscriber.exe SUB3
```

**Linux/macOS - Terminal 5 (PUB1)**:
```bash
./publisher PUB1
```

**Linux/macOS - Terminal 6 (PUB2)**:
```bash
./publisher PUB2
```

**Windows - Terminal 5 (PUB1)**:
```bash
publisher.exe PUB1
```

**Windows - Terminal 6 (PUB2)**:
```bash
publisher.exe
[SUB1] Waiting for messages...
```

### Step 3: Start the Publishers

Open **two separate terminals** (one for each publisher) and run:

**Terminal 5 - PUB1**:
```bash
./publisher PUB1
```

**Terminal 6 - PUB2**:
```bash
./publisher PUB2
```

**Expected Output** (for PUB1):
```
**Linux/macOS**:
```bash
python3 visualizer.py
```

**Windows**:
```bash
python visualizer.py
```

**macOS (if Python 3 not found)**

### Step 4 (Optional): Run the Visualizer

In another terminal, run the Python visualizer:

```bash
python3 visualizer.py
```

Or on Windows:
```bash
python visualizer.py
```

## Expected Message Flow Example

### Timeline

```
T=0s:   PUB1 publishes "vkohli" to sports
        ↓ Broker routes to SUB1 and SUB3 (subscribed to sports)
        SUB1 receives: "sports:vkohli"
        SUB3 receives: "sports:vkohli"

T=2s:   PUB1 publishes "rainy" to weather
        ↓ Broker routes to SUB1 (subscribed to weather)
        SUB1 receives: "weather:rainy"

T=5s:   PUB2 publishes "cricket" to technology
        ↓ Broker routes to SUB2 and SUB3 (subscribed to technology)
        SUB2 receives: "technology:cricket"
        SUB3 receives: "technology:cricket"

T=10s:  Cycle repeats...
```

## Message Format Details

### Registration Messages

**Publishers**:
```
PUBLISHER PUB1
```

**Subscribers**:
```
SUBSCRIBER SUB1
```

### Data Messages

**Publisher to Broker** (format: `PUBLISHER_NAME:TOPIC:MESSAGE`):
```
PUB1:sports:vkohli
PUB1:weather:rainy
PUB2:technology:cricket
```

**Broker to Subscriber** (format: `TOPIC:MESSAGE`):
```
sports:vkohli
weather:rainy
technology:cricket
```

## Visualizer Features

The Tkinter-based visualizer (`visualizer.py`) displays:

1. **System Topology**
   - Publishers on the left
   - Broker in the center
   - Subscribers on the right

2. **Visual Elements**
   - Color-coded boxes for each component
   - Topic labels under publishers and subscribers
   - Connection lines showing communication paths

3. **Message Log**
   - Real-time display of all messages
   - Timestamp for each event
   - Routing information showing which subscribers receive which messages

4. **Controls**
   - **Start Simulation**: Begin the message flow
   - **Pause/Resume**: Control simulation execution
   - **Reset**: Clear logs and restart

## Network Details

### Ports and Connection

- **Broker Server Port**: 5000
- **Broker Server IP**: 127.0.0.1 (localhost)
- **Protocol**: TCP
- **Connection Type**: Persistent (long-lived)

### Concurrent Connection Handling

The broker uses the `poll()` system call to handle multiple concurrent client connections:
- Scalable for multiple publishers and subscribers
- Non-blocking I/O operations
- Efficient resource utilization

## Key Implementation Details

### Concurrency Model

- **Broker**: Uses `poll()` for multiplexed I/O
- **Publishers & Subscribers**: Single-threaded, persistent connections
- **Thread-safety**: Mutex locks for shared data structures (if needed)

### Data Structures (Broker)

```c
struct subscriber {
    int socket;
    char name[20];
    int subscribed_topics[MAX_TOPICS];
};

struct publisher {
    int socket;
    char name[20];
    int allowed_topics[MAX_TOPICS];
};
```

### Message Routing Logic

1. Broker receives message from publisher
2. Validates publisher's permission for the topic
3. Identifies all subscribers subscribed to that topic
4. Forwards message to each subscribed subscriber
5. Logs the action

## Error Handling

The system handles:
- Connection failures
- Socket errors
- Invalid topic access
- Unauthorized publisher attempts
- Client disconnections

All errors are logged to the console with descriptive messages.

## Testing Checklist

- [ ] Broker starts successfully
- [ ] All subscribers connect and display subscriptions
- [ ] All publishers connect and can publish
- [ ] PUB1 can publish to sports and weather
- [ ] PUB2 can publish to technology only
- [ ] SUB1 receives sports and weather messages
- [ ] SUB2 receives technology messages
- [ ] SUB3 receives sports and technology messages
- [ ] Messages alternate between PUB1 and PUB2 every 5 seconds
- [ ] Visualizer displays message flow correctly

## Troubleshooting

### Connection Refused Error
- Ensure broker server is running
- Check if port 5000 is not in use: `lsof -i :5000` (on Linux/macOS)
- Try killing any existing processes on port 5000

### Compilation Errors
- Ensure `gcc` is installed: `gcc --version`
- Check for missing pthread library: try adding `-pthread` flag
- On macOS, you might need Xcode Command Line Tools: `xcode-select --install`

### No Messages Appearing
- Check broker logs for connection confirmations
- Verify all subscribers are connected
- Ensure publishers are running
- Check firewall settings

### Visualizer Not Running
- Ensure Python 3.x is installed: `python3 --version`
- Install tkinter if needed: `pip install tk`
- Run with `python3 visualizer.py`

## Project Structure

```
CN_lab3/
├── broker_server.c       # Broker server implementation
├── publisher.c           # Publisher implementation (PUB1/PUB2)
├── subscriber.c          # Subscriber implementation (SUB1/SUB2/SUB3)
├── visualizer.py         # Tkinter-based visualizer
├── Makefile              # Build automation (optional)
└── README.md             # This file
```

## Makefile Usage

### Available Targets

```bash
make              # Compile all programs
make broker       # Compile broker only
make publishers   # Compile publishers only
make subscribers  # Compile subscribers only
make clean        # Remove compiled binaries
make run-broker   # Run broker (background)
make stop-broker  # Stop the broker
help              # Show help
```

## Performance Considerations

- **Latency**: Messages are forwarded immediately by the broker
- **Throughput**: Limited by socket buffer sizes (typically sufficient for this application)
- **Scalability**: Can handle multiple publishers/subscribers efficiently with `poll()`

## Future Enhancements

- Add message persistence (logging to database)
- Implement message queuing
- Add subscriber groups
- Support for dynamic subscription/unsubscription
- Message encryption (TLS/SSL)
- Load balancing across multiple brokers
- Advanced filtering by message content

## Author Notes

This implementation demonstrates:
- TCP socket programming fundamentals
- Multiplexed I/O using `poll()`
- Publisher-Subscriber architectural pattern
- Concurrent client handling
- Message routing algorithms
- Persistent network connections

## References

- TCP/IP Socket Programming: Stevens & Fenner
- Linux man pages: `poll()`, `socket()`, `send()`, `recv()`
- POSIX Socket API documentation

## License

This project is provided for educational purposes.

---

**Last Updated**: March 2026
