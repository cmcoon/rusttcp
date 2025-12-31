#!/usr/bin/env python3
"""
Lesson 3: Protocol Visualizer
==============================

This script visualizes TCP protocol behavior including:
- Three-way handshake
- Sequence numbers
- Acknowledgments
- Connection teardown

TCP Three-Way Handshake:
-----------------------
Client                          Server
  |                               |
  |-------- SYN (seq=x) -------->|
  |                               |
  |<--- SYN-ACK (seq=y, ack=x+1)-|
  |                               |
  |-------- ACK (ack=y+1) ------->|
  |                               |
  |      [Connection Established]  |
  |                               |

TCP Sequence Numbers:
--------------------
- Each byte of data has a sequence number
- Initial sequence number (ISN) is random
- Sequence numbers increment by data length
- ACK number = next expected sequence number

TCP Flow Control:
----------------
- Window size: Amount of data receiver can accept
- Sender can't send more than receiver's window
- Window updates sent in ACK packets
"""

import socket
import time
import sys

class TCPVisualizer:
    """
    Visualize TCP connection behavior.
    """
    
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.sock = None
        
    def visualize_handshake(self):
        """
        Visualize TCP three-way handshake.
        """
        print("\n" + "=" * 60)
        print("TCP THREE-WAY HANDSHAKE")
        print("=" * 60)
        print("\nClient                          Server")
        print("  |                               |")
        print("  |-------- SYN (seq=x) -------->|")
        print("  |  [Requesting connection]     |")
        time.sleep(0.5)
        
        print("  |                               |")
        print("  |<--- SYN-ACK (seq=y, ack=x+1)-|")
        print("  |  [Acknowledging + accepting]  |")
        time.sleep(0.5)
        
        print("  |                               |")
        print("  |-------- ACK (ack=y+1) ------->|")
        print("  |  [Acknowledging server SYN]   |")
        time.sleep(0.5)
        
        print("  |                               |")
        print("  |      [CONNECTION ESTABLISHED] |")
        print("  |                               |")
        
    def visualize_data_transfer(self, data):
        """
        Visualize data transfer with sequence numbers.
        """
        print("\n" + "=" * 60)
        print("DATA TRANSFER")
        print("=" * 60)
        
        # Simulate sequence numbers (in real TCP, these are 32-bit numbers)
        seq_num = 1000  # Initial sequence number (simplified)
        ack_num = 2000  # Server's initial sequence number
        
        print(f"\nSending data: '{data}'")
        print(f"  Sequence number: {seq_num}")
        print(f"  Data length: {len(data)} bytes")
        
        print("\nClient                          Server")
        print("  |                               |")
        print(f"  |---- DATA (seq={seq_num}, len={len(data)}) ---->|")
        time.sleep(0.3)
        
        # Update sequence number
        seq_num += len(data)
        ack_num = seq_num  # Server ACKs by setting ack = next expected seq
        
        print("  |                               |")
        print(f"  |<--- ACK (ack={ack_num}) -------|")
        print("  |  [Data received successfully]  |")
        
        return seq_num, ack_num
    
    def visualize_teardown(self):
        """
        Visualize TCP connection teardown (4-way handshake).
        """
        print("\n" + "=" * 60)
        print("CONNECTION TEARDOWN (4-WAY HANDSHAKE)")
        print("=" * 60)
        print("\nClient                          Server")
        print("  |                               |")
        print("  |-------- FIN ---------------- >|")
        print("  |  [Client wants to close]      |")
        time.sleep(0.5)
        
        print("  |                               |")
        print("  |<--- ACK ----------------------|")
        print("  |  [Server acknowledges]        |")
        time.sleep(0.5)
        
        print("  |                               |")
        print("  |<--- FIN ----------------------|")
        print("  |  [Server also wants to close] |")
        time.sleep(0.5)
        
        print("  |                               |")
        print("  |-------- ACK ---------------->|")
        print("  |  [Client acknowledges]       |")
        time.sleep(0.5)
        
        print("  |                               |")
        print("  |      [CONNECTION CLOSED]      |")
        print("  |                               |")
    
    def connect_and_visualize(self):
        """
        Connect to server and visualize the process.
        """
        try:
            # Visualize handshake
            self.visualize_handshake()
            
            # Actually connect
            print("\n[Actually connecting...]")
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            print(f"[Connected! Local: {self.sock.getsockname()}, Remote: {self.sock.getpeername()}]")
            
            # Visualize data transfer
            message = "Hello, TCP!"
            self.visualize_data_transfer(message)
            
            # Actually send data
            print("\n[Actually sending data...]")
            self.sock.send(message.encode('utf-8'))
            
            # Receive response
            response = self.sock.recv(1024)
            print(f"[Received: {response.decode('utf-8')}]")
            
            # Visualize teardown
            self.visualize_teardown()
            
            # Actually close
            print("\n[Actually closing connection...]")
            self.sock.close()
            print("[Connection closed]")
            
        except ConnectionRefusedError:
            print(f"\nError: Could not connect to {self.host}:{self.port}")
            print("Make sure server is running!")
        except Exception as e:
            print(f"\nError: {e}", file=sys.stderr)
            if self.sock:
                self.sock.close()

def explain_tcp_concepts():
    """
    Explain TCP concepts.
    """
    print("\n" + "=" * 60)
    print("TCP KEY CONCEPTS")
    print("=" * 60)
    
    print("""
1. RELIABILITY
   - TCP guarantees data delivery
   - Lost packets are retransmitted
   - Out-of-order packets are reordered
   - Duplicate packets are discarded

2. SEQUENCE NUMBERS
   - Every byte has a sequence number
   - Used to detect lost/duplicate packets
   - Used to reorder out-of-order packets
   - 32-bit numbers (0 to 4,294,967,295)

3. ACKNOWLEDGMENTS (ACKs)
   - Receiver sends ACK to confirm receipt
   - ACK number = next expected sequence number
   - Cumulative: ACK 1000 means "I received up to 999"

4. FLOW CONTROL
   - Window size limits how much sender can send
   - Prevents overwhelming receiver
   - Window advertised in every ACK

5. CONGESTION CONTROL
   - Adjusts sending rate based on network conditions
   - Prevents network congestion
   - Algorithms: Slow Start, Congestion Avoidance

6. CONNECTION STATES
   - CLOSED: No connection
   - LISTEN: Server waiting
   - SYN_SENT: Client connecting
   - ESTABLISHED: Connected
   - FIN_WAIT: Closing
   - TIME_WAIT: Final cleanup
    """)

def main():
    """
    Main function.
    """
    print("TCP/IP Protocol Visualizer")
    print("=" * 60)
    
    # Explain concepts
    explain_tcp_concepts()
    
    # Visualize connection
    if len(sys.argv) >= 3:
        host = sys.argv[1]
        port = int(sys.argv[2])
        
        visualizer = TCPVisualizer(host, port)
        visualizer.connect_and_visualize()
    else:
        print("\nUsage: python3 lesson3_protocol_visualizer.py <host> <port>")
        print("Example: python3 lesson3_protocol_visualizer.py 127.0.0.1 8080")
        print("\nMake sure to start a server first:")
        print("  python3 lesson1_echo_server.py")

if __name__ == "__main__":
    main()

"""
Exercise 1: Run the visualizer
-------------------------------
1. Start echo server: python3 lesson1_echo_server.py
2. Run: python3 lesson3_protocol_visualizer.py 127.0.0.1 8080
3. Observe the visualization

Exercise 2: Enhance visualization
----------------------------------
1. Add actual sequence number tracking
2. Show window size changes
3. Visualize retransmissions
4. Show RTT (Round Trip Time) measurements

Exercise 3: Compare with Wireshark
-----------------------------------
1. Capture packets with Wireshark
2. Compare visualization with actual packets
3. Verify sequence numbers match
4. Observe TCP options
"""

