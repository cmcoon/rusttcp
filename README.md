# TCP/IP Implementation Learning Project
## From High-Level Python to Low-Level Rust

Welcome! This project is designed to teach you TCP/IP networking from the ground up, starting with Python's high-level abstractions and progressing to low-level implementation in Rust.

---

## 📚 What You'll Learn

- **TCP/IP Fundamentals**: Understanding how network protocols work
- **Socket Programming**: Building network applications in Python
- **Rust Systems Programming**: Memory-safe low-level network code
- **Protocol Implementation**: Building your own TCP stack from scratch

---

## 🚀 Quick Start

### Prerequisites

Before you begin, ensure you have:

1. **Python 3.8+** installed
   - Check: `python3 --version` or `python --version`
   - Download: https://www.python.org/downloads/

2. **Rust Toolchain** (for later lessons)
   - Install: `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh`
   - Or visit: https://www.rust-lang.org/tools/install
   - Verify: `rustc --version` and `cargo --version`

3. **Text Editor or IDE**
   - VS Code with Python and Rust extensions (recommended)
   - Or any editor you're comfortable with

4. **Terminal/Command Line** access

---

## 📦 Project Setup

### 1. Clone or Navigate to Project Directory

```bash
cd /home/colin/rusttcp
```

### 2. Create Project Structure

```bash
# Create directories
mkdir -p python rust docs

# Verify structure
ls -la
```

### 3. Python Environment Setup (Recommended)

Create a virtual environment to isolate dependencies:

```bash
# Create virtual environment
python3 -m venv venv

# Activate it (Linux/macOS)
source venv/bin/activate

# Activate it (Windows)
# venv\Scripts\activate

# Install Python dependencies (if any)
pip install scapy  # For packet analysis in Lesson 3
```

### 4. Rust Environment Setup

Rust projects use Cargo (Rust's package manager). For individual lessons:

```bash
# Create a new Rust project (example for lesson 4)
cd rust
cargo new lesson4_ownership_examples
cd lesson4_ownership_examples
cargo run  # Builds and runs the project
```

---

## 📖 How to Use This Project

### Learning Path

1. **Start with LESSON_PLAN.md** - Read the overview and understand the structure
2. **Follow lessons sequentially** - Each lesson builds on the previous one
3. **Read the starter code** - Each Python lesson has starter templates
4. **Complete exercises** - Build and test your implementations
5. **Track progress** - Check off completed lessons in LESSON_PLAN.md

### File Organization

```
rusttcp/
├── README.md                    # This file - setup and overview
├── LESSON_PLAN.md               # Detailed lesson plan with explanations
├── python/                      # Python lessons (high-level)
│   ├── lesson1_*.py            # Socket programming basics
│   ├── lesson2_*.py            # HTTP server/client
│   └── lesson3_*.py            # Packet analysis
├── rust/                        # Rust lessons (low-level)
│   ├── lesson4_*.rs            # Rust basics
│   ├── lesson5_*.rs            # Async programming
│   └── lesson6-11_*.rs         # Low-level TCP implementation
└── docs/                        # Additional documentation
```

---

## 🔧 Development Environment Setup

### Python Setup

#### Install Python (if not installed)

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

**macOS:**
```bash
# Using Homebrew
brew install python3
```

**Windows:**
- Download from https://www.python.org/downloads/
- Check "Add Python to PATH" during installation

#### Verify Python Installation

```bash
python3 --version  # Should show Python 3.8 or higher
pip3 --version     # Should show pip version
```

#### Install Python Dependencies

```bash
# Activate virtual environment first
source venv/bin/activate  # Linux/macOS
# OR
venv\Scripts\activate     # Windows

# Install packages
pip install scapy  # For packet manipulation and analysis
```

**What is scapy?**
- **Scapy** is a Python library for packet manipulation
- Allows you to create, send, and analyze network packets
- Used in Lesson 3 for packet analysis

---

### Rust Setup

#### Install Rust

**Linux/macOS:**
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

**Windows:**
- Download and run `rustup-init.exe` from https://rustup.rs/
- Or use the command above in PowerShell/Git Bash

**After installation:**
```bash
# Restart your terminal or run:
source $HOME/.cargo/env

# Verify installation
rustc --version   # Rust compiler version
cargo --version   # Cargo package manager version
```

#### What is Cargo?

- **Cargo** is Rust's build system and package manager
- Similar to `pip` for Python or `npm` for Node.js
- Handles compilation, dependencies, and project management

#### Create Your First Rust Project

```bash
cd rust
cargo new hello_world
cd hello_world
cargo run  # Compiles and runs the project
```

**Project Structure:**
```
hello_world/
├── Cargo.toml    # Project configuration and dependencies
├── src/
│   └── main.rs   # Main source code
└── target/       # Build artifacts (created by cargo)
```

---

## 🛠️ Useful Tools

### Network Tools

#### netcat (nc)
- **What it is**: A simple utility for reading/writing network connections
- **Install**: 
  - Linux: `sudo apt install netcat` or `sudo apt install nc`
  - macOS: Usually pre-installed
  - Windows: Use `ncat` from Nmap or WSL
- **Usage**: `nc localhost 8080` (connects to port 8080)

#### Wireshark
- **What it is**: Network protocol analyzer (GUI tool)
- **Why use it**: Visualize network packets, see TCP/IP in action
- **Install**: https://www.wireshark.org/download.html
- **Note**: Requires admin/root privileges to capture packets

#### tcpdump
- **What it is**: Command-line packet analyzer
- **Install**: 
  - Linux: `sudo apt install tcpdump`
  - macOS: Usually pre-installed
- **Usage**: `sudo tcpdump -i any port 8080` (captures packets on port 8080)

### Code Editors

#### VS Code (Recommended)
- **Extensions**:
  - Python (by Microsoft)
  - Rust Analyzer (rust-lang.rust-analyzer)
  - Better TOML (for Cargo.toml files)

#### Other Options
- **IntelliJ IDEA** with Rust plugin
- **Vim/Neovim** with appropriate plugins
- **Any editor** you're comfortable with

---

## 📝 Common Abbreviations and Terms

### Network Terms

- **TCP**: Transmission Control Protocol - Reliable, connection-oriented protocol
- **UDP**: User Datagram Protocol - Fast, connectionless protocol
- **IP**: Internet Protocol - Routes packets across networks
- **HTTP**: HyperText Transfer Protocol - Web protocol (application layer)
- **HTTPS**: HTTP Secure - HTTP with encryption (TLS/SSL)
- **RFC**: Request for Comments - Official protocol specifications
- **SYN**: Synchronize - TCP packet flag for connection initiation
- **ACK**: Acknowledge - TCP packet flag for acknowledgment
- **FIN**: Finish - TCP packet flag for connection termination
- **RTT**: Round Trip Time - Time for packet to go and come back
- **RTO**: Retransmission Timeout - Time to wait before retransmitting

### Rust Terms

- **Cargo**: Rust's package manager and build system
- **crate**: A Rust package/library
- **ownership**: Rust's memory management system
- **borrowing**: Using references without taking ownership
- **lifetime**: How long a reference is valid
- **trait**: Similar to interfaces in other languages
- **enum**: A type that can be one of several variants
- **Result<T, E>**: Type for error handling (Ok or Err)
- **Option<T>**: Type for nullable values (Some or None)
- **async/await**: Asynchronous programming syntax
- **tokio**: Popular async runtime for Rust

### Python Terms

- **socket**: Endpoint for network communication
- **bind**: Associate socket with address/port
- **listen**: Make socket accept connections
- **accept**: Wait for incoming connection
- **recv**: Receive data from socket
- **send**: Send data through socket

---

## 🧪 Testing Your Setup

### Test Python

```bash
# Create a test file
cat > python/test_setup.py << 'EOF'
#!/usr/bin/env python3
import socket
print("Python socket module imported successfully!")
print(f"Python version: {socket.__version__ if hasattr(socket, '__version__') else 'N/A'}")
EOF

# Run it
python3 python/test_setup.py
```

### Test Rust

```bash
# Create a test project
cd rust
cargo new test_setup
cd test_setup

# Edit src/main.rs
cat > src/main.rs << 'EOF'
fn main() {
    println!("Rust is working!");
    println!("Testing std::net module...");
    use std::net::TcpListener;
    println!("std::net imported successfully!");
}
EOF

# Run it
cargo run
```

---

## 🐛 Troubleshooting

### Python Issues

**Problem**: `python3: command not found`
- **Solution**: Install Python or use `python` instead of `python3`

**Problem**: `ModuleNotFoundError: No module named 'scapy'`
- **Solution**: `pip3 install scapy` (or `pip install scapy`)

**Problem**: Permission denied when binding to port
- **Solution**: Use ports > 1024, or run with `sudo` (not recommended for learning)

### Rust Issues

**Problem**: `rustc: command not found`
- **Solution**: Install Rust using rustup (see Rust Setup section)

**Problem**: `cargo: command not found`
- **Solution**: Restart terminal or run `source $HOME/.cargo/env`

**Problem**: Compilation errors
- **Solution**: Read error messages carefully - Rust compiler gives excellent error messages with suggestions

**Problem**: Raw socket permission denied
- **Solution**: Raw sockets require root/admin privileges. Use `sudo` on Linux or run as administrator on Windows

---

## 📚 Additional Resources

### TCP/IP Learning
- **RFC 793**: TCP Specification - https://tools.ietf.org/html/rfc793
- **RFC 791**: IP Specification - https://tools.ietf.org/html/rfc791
- **TCP/IP Illustrated, Volume 1** by W. Richard Stevens

### Rust Learning
- **The Rust Book**: https://doc.rust-lang.org/book/
- **Rust by Example**: https://doc.rust-lang.org/rust-by-example/
- **Rustlings**: https://github.com/rust-lang/rustlings (interactive exercises)

### Network Programming
- **Beej's Guide to Network Programming**: https://beej.us/guide/bgnet/
- **Tokio Tutorial**: https://tokio.rs/tokio/tutorial

---

## 🎯 Next Steps

1. ✅ **Read LESSON_PLAN.md** - Understand the learning path
2. ✅ **Complete setup** - Ensure Python and Rust are installed
3. ✅ **Start Lesson 1** - Begin with Python socket programming
4. ✅ **Track progress** - Check off completed lessons

---

## 💡 Tips for Success

1. **Don't skip Python lessons** - They build foundational understanding
2. **Read error messages** - Both Python and Rust give helpful errors
3. **Experiment** - Modify code, break things, learn from mistakes
4. **Use Wireshark** - Visualize what your code is doing
5. **Take breaks** - Learning systems programming takes time
6. **Ask questions** - Use Stack Overflow, Rust Discord, or Python forums

---

## 📞 Getting Help

- **Python**: https://docs.python.org/3/library/socket.html
- **Rust**: https://doc.rust-lang.org/std/net/index.html
- **Rust Community**: https://www.rust-lang.org/community
- **Stack Overflow**: Tag questions with `python`, `rust`, `tcp`, `networking`

---

## 🎓 Project Goals

By the end of this project, you should be able to:

- ✅ Understand TCP/IP protocol stack
- ✅ Write network applications in Python
- ✅ Understand Rust's ownership system
- ✅ Implement low-level network protocols in Rust
- ✅ Build a minimal TCP stack from scratch
- ✅ Debug network issues effectively

---

**Happy Learning! 🚀**

Start with `LESSON_PLAN.md` and begin your journey into TCP/IP implementation!

