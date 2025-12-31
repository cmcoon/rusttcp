#!/usr/bin/env python3
"""
Lesson 1: TCP Echo Client
==========================

This is a simple TCP client that connects to the echo server
and sends messages, receiving echoed responses.

Client Socket Functions:
- socket(): Creates a socket endpoint
- connect(): Establishes connection to server
- send(): Sends data to server
- recv(): Receives data from server
- close(): Closes the connection

Client vs Server:
- Server: Waits for connections (passive)
- Client: Initiates connections (active)
"""

import socket
import sys

# Configuration - must match server
HOST = '127.0.0.1'  # Server's IP address (localhost for local testing)
PORT = 8080         # Server's port number

def main():
    """
    Main function to run the echo client.
    """
    # Create a socket object
    # AF_INET = IPv4 address family
    # SOCK_STREAM = TCP socket type
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        # Connect to the server
        # This establishes a TCP connection (3-way handshake happens here)
        print(f"Connecting to {HOST}:{PORT}...")
        client_socket.connect((HOST, PORT))
        print("Connected to server!")
        print("Type messages to send (type 'quit' to exit)")
        print("-" * 50)
        
        # Communication loop
        while True:
            # Get input from user
            message = input("You: ")
            
            # Check for quit command
            if message.lower() == 'quit':
                print("Disconnecting...")
                break
            
            # Send message to server
            # encode() converts string to bytes (required by send())
            client_socket.send(message.encode('utf-8'))
            
            # Receive response from server
            # 1024 is buffer size (max bytes to receive)
            response = client_socket.recv(1024)
            
            # If no data received, server closed connection
            if not response:
                print("Server closed connection")
                break
            
            # Decode bytes to string and display
            echoed_message = response.decode('utf-8')
            print(f"Server: {echoed_message}")
        
    except ConnectionRefusedError:
        print(f"Error: Could not connect to {HOST}:{PORT}")
        print("Make sure the server is running!")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nDisconnecting...")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        # Clean up: close socket
        client_socket.close()
        print("Connection closed")

if __name__ == "__main__":
    main()

"""
Exercise 1: Test the client
----------------------------
1. Make sure the echo server (lesson1_echo_server.py) is running
2. Run: python3 lesson1_echo_client.py
3. Type messages and see them echoed back
4. Type 'quit' to disconnect

Exercise 2: Modify the client
------------------------------
1. Add command-line arguments for HOST and PORT
2. Add a timeout for connection attempts
3. Send multiple messages automatically
4. Display connection statistics (bytes sent/received)

Exercise 3: Error handling
---------------------------
1. Handle network errors gracefully
2. Retry connection if it fails
3. Handle partial messages (if message is larger than buffer)
4. Add timeout for recv() operations

Example: Using command-line arguments
--------------------------------------
import sys
if len(sys.argv) == 3:
    HOST = sys.argv[1]
    PORT = int(sys.argv[2])
"""

