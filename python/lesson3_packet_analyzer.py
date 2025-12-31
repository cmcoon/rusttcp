#!/usr/bin/env python3
"""
Lesson 3: Packet Analyzer
==========================

This script analyzes TCP/IP packets to understand protocol structure.
We'll use Python's socket library and optionally scapy for deeper analysis.

TCP Packet Structure:
--------------------
[IP Header] [TCP Header] [Data]

IP Header (20 bytes minimum):
- Version (4 bits)
- Header Length (4 bits)
- Type of Service (8 bits)
- Total Length (16 bits)
- Identification (16 bits)
- Flags (3 bits)
- Fragment Offset (13 bits)
- TTL (8 bits)
- Protocol (8 bits) - 6 for TCP
- Header Checksum (16 bits)
- Source IP (32 bits)
- Destination IP (32 bits)

TCP Header (20 bytes minimum):
- Source Port (16 bits)
- Destination Port (16 bits)
- Sequence Number (32 bits)
- Acknowledgment Number (32 bits)
- Data Offset (4 bits)
- Reserved (3 bits)
- Flags (9 bits): URG, ACK, PSH, RST, SYN, FIN
- Window Size (16 bits)
- Checksum (16 bits)
- Urgent Pointer (16 bits)
- Options (variable)

TCP Flags:
- SYN: Synchronize (start connection)
- ACK: Acknowledge (acknowledge data)
- FIN: Finish (close connection)
- RST: Reset (abort connection)
- PSH: Push (send data immediately)
- URG: Urgent (urgent data)

Note: Raw packet access requires root/admin privileges on most systems.
This script focuses on analyzing packets we can capture with regular sockets.
"""

import socket
import struct
import sys
from datetime import datetime

def analyze_tcp_connection(host, port):
    """
    Analyze TCP connection by connecting and observing behavior.
    """
    print(f"Analyzing TCP connection to {host}:{port}")
    print("=" * 60)
    
    # Create socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        # Set socket options for analysis
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        # Get socket info before connection
        print("\nBefore connection:")
        print(f"  Socket type: {sock.type}")
        print(f"  Socket family: {sock.family}")
        
        # Connect (this triggers TCP 3-way handshake)
        print(f"\nConnecting to {host}:{port}...")
        print("  [This triggers TCP 3-way handshake]")
        print("  1. Client sends SYN")
        print("  2. Server responds with SYN-ACK")
        print("  3. Client sends ACK")
        
        sock.connect((host, port))
        
        print("\nConnection established!")
        print(f"  Local address: {sock.getsockname()}")
        print(f"  Remote address: {sock.getpeername()}")
        
        # Send some data
        message = "Hello, Server!"
        print(f"\nSending data: '{message}'")
        sock.send(message.encode('utf-8'))
        print("  [TCP ensures reliable delivery]")
        print("  [TCP maintains sequence numbers]")
        
        # Receive response
        response = sock.recv(1024)
        print(f"\nReceived response: {response.decode('utf-8')}")
        
        # Close connection (TCP teardown)
        print("\nClosing connection...")
        print("  [TCP 4-way handshake for graceful close]")
        print("  1. Client sends FIN")
        print("  2. Server responds with ACK")
        print("  3. Server sends FIN")
        print("  4. Client responds with ACK")
        
        sock.close()
        print("Connection closed")
        
    except ConnectionRefusedError:
        print(f"Error: Connection refused. Is server running on {host}:{port}?")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)

def demonstrate_tcp_states():
    """
    Demonstrate TCP connection states.
    """
    print("\nTCP Connection States:")
    print("=" * 60)
    print("""
    CLOSED      - No connection exists
    LISTEN      - Server waiting for connection
    SYN_SENT    - Client sent SYN, waiting for response
    SYN_RCVD    - Server received SYN, sent SYN-ACK
    ESTABLISHED - Connection is open, data can flow
    FIN_WAIT_1  - Application closed, sent FIN
    FIN_WAIT_2  - Received ACK for FIN, waiting for remote FIN
    CLOSE_WAIT  - Received FIN, waiting for application to close
    CLOSING     - Both sides sent FIN, waiting for ACKs
    LAST_ACK    - Sent FIN, waiting for final ACK
    TIME_WAIT   - Waiting to ensure remote received final ACK
    """)

def analyze_socket_options():
    """
    Analyze socket options that affect TCP behavior.
    """
    print("\nTCP Socket Options:")
    print("=" * 60)
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Get default values
    print("\nDefault socket options:")
    
    # TCP_NODELAY (Nagle's algorithm)
    nodelay = sock.getsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY)
    print(f"  TCP_NODELAY: {nodelay} (0=disabled, Nagle's algorithm enabled)")
    
    # SO_REUSEADDR
    reuseaddr = sock.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR)
    print(f"  SO_REUSEADDR: {reuseaddr}")
    
    # SO_KEEPALIVE
    keepalive = sock.getsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE)
    print(f"  SO_KEEPALIVE: {keepalive}")
    
    # Receive buffer size
    recv_buf = sock.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF)
    print(f"  SO_RCVBUF: {recv_buf} bytes")
    
    # Send buffer size
    send_buf = sock.getsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF)
    print(f"  SO_SNDBUF: {send_buf} bytes")
    
    sock.close()

def main():
    """
    Main function.
    """
    print("TCP/IP Packet Analyzer")
    print("=" * 60)
    
    # Demonstrate TCP states
    demonstrate_tcp_states()
    
    # Analyze socket options
    analyze_socket_options()
    
    # Try to analyze a connection
    if len(sys.argv) >= 3:
        host = sys.argv[1]
        port = int(sys.argv[2])
        analyze_tcp_connection(host, port)
    else:
        print("\nUsage: python3 lesson3_packet_analyzer.py <host> <port>")
        print("Example: python3 lesson3_packet_analyzer.py 127.0.0.1 8080")
        print("\nNote: For deeper packet analysis, install scapy:")
        print("  pip install scapy")
        print("\nThen use Wireshark or tcpdump to capture packets:")
        print("  sudo tcpdump -i any port 8080")

if __name__ == "__main__":
    main()

"""
Exercise 1: Run the analyzer
-----------------------------
1. Start echo server: python3 lesson1_echo_server.py
2. Run: python3 lesson3_packet_analyzer.py 127.0.0.1 8080
3. Observe TCP connection behavior

Exercise 2: Install and use scapy
----------------------------------
1. Install: pip install scapy
2. Use scapy to capture and analyze packets
3. Print TCP header fields
4. Track sequence numbers

Exercise 3: Use Wireshark
--------------------------
1. Install Wireshark
2. Start capture on loopback interface
3. Run your client/server
4. Observe TCP handshake, data transfer, teardown

Example: Using scapy (requires root/admin)
-------------------------------------------
from scapy.all import *

def packet_callback(packet):
    if packet.haslayer(TCP):
        print(f"TCP Packet: {packet[TCP].sport} -> {packet[TCP].dport}")
        print(f"  Flags: SYN={packet[TCP].flags & 0x02}, "
              f"ACK={packet[TCP].flags & 0x10}, "
              f"FIN={packet[TCP].flags & 0x01}")

sniff(filter="tcp port 8080", prn=packet_callback)
"""

