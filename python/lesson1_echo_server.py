#!/usr/bin/env python3
"""
Lesson 1: TCP Echo Server
==========================

This is a simple TCP (Transmission Control Protocol) echo server.
It listens for incoming connections and echoes back whatever the client sends.

TCP Basics:
- TCP is connection-oriented: client and server establish a connection before data transfer
- TCP is reliable: guarantees data delivery and order
- TCP uses ports to identify services (0-65535, ports < 1024 require root/admin)

Socket Functions Used:
- socket(): Creates a socket endpoint
- bind(): Associates socket with an IP address and port
- listen(): Makes socket accept incoming connections
- accept(): Waits for and accepts a connection (blocks until client connects)
- recv(): Receives data from the connected socket
- send(): Sends data through the connected socket
- close(): Closes the socket

What is a socket?
A socket is an endpoint for network communication. Think of it as a phone:
- Server socket = phone waiting for calls
- Client socket = phone making a call
"""

import socket
import sys

# Configuration
HOST = '127.0.0.1'  # localhost - IP address of this machine
PORT = 8080         # Port number (use > 1024 to avoid needing root/admin)

def close_sockets(client_socket=None, server_socket=None):
    """
    Close client and server sockets safely.
    
    Args:
        client_socket: The client socket to close (optional)
        server_socket: The server socket to close (optional)
    """
    print("Closing sockets...")
    if client_socket:
        client_socket.close()
    if server_socket:
        server_socket.close()
    print("Server stopped")

def main():
    """
    Main function to run the echo server.
    """
    # Create a socket object
    # AF_INET = IPv4 address family
    # SOCK_STREAM = TCP socket type (reliable, connection-oriented)
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # SO_REUSEADDR allows reuse of the address/port immediately after closing
    # Without this, you might get "Address already in use" errors
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    # Set timeout for recv() operations (in seconds)
    # This prevents recv() from blocking indefinitely
    RECV_TIMEOUT = 30  # 30 seconds timeout
    client_socket = None
    
    try:
        # Bind the socket to the address and port
        # This associates the socket with a specific IP and port
        print(f"Binding to {HOST}:{PORT}...")
        server_socket.bind((HOST, PORT))
        
        # Listen for incoming connections
        # The argument (5) is the backlog - max queued connections
        server_socket.listen(5)
        print(f"Echo server listening on {HOST}:{PORT}")
        print("Waiting for connections...")
        print("(Press Ctrl+C to stop)")
        
        # Accept a connection
        # This blocks until a client connects
        # Returns: (new_socket, client_address)
        client_socket, client_address = server_socket.accept()
        print(f"Connection established with {client_address}")
        
        # Set timeout for recv() operations on the client socket
        client_socket.settimeout(RECV_TIMEOUT)
        received = 0
        
        # Communication loop
        while True:
            # Receive data from client
            # 1024 is buffer size (max bytes to receive at once)
            # Returns bytes object (not string!)
            # Will raise socket.timeout if no data received within RECV_TIMEOUT seconds
            try:
                data = client_socket.recv(1024)
            except socket.timeout:
                print(f"No data received within {RECV_TIMEOUT} seconds. Closing connection.")
                break
            
            # If no data received, client closed connection
            if not data:
                print("Client closed connection")
                break
            
            # Decode bytes to string for display
            messageRaw = data
            message = data.decode('utf-8')
            # Strip whitespace (newlines, spaces) for comparison
            if message.strip().lower().startswith("close"):  # More flexible
                print(f"Received Close Command")
                close_sockets(client_socket, server_socket)
                break

            print(f"Received: {message}")
            print(f"Bytes received: {len(data)} bytes")
            print(f"Characters: {len(message)} chars")
            print(f"Raw (repr): {messageRaw}")
            print(f"Hex: {messageRaw.hex()}")
            print(f"Bytes (decimal): {list(messageRaw)}")
            print(f"Bytes (binary): {[bin(b) for b in messageRaw]}")
            received+=1
            print(f"Total received: {received} messages")

            # Echo the data back to client
            # send() requires bytes, so encode string to bytes
            try:
                client_socket.send(data)
                print(f"Echoed: {message}")
            except (ConnectionError, BrokenPipeError, OSError) as e:
                print(f"Connection error while sending: {e}")
                break
        
    except OSError as e:
        # Handle "Address already in use" error
        if e.errno == 98 or "Address already in use" in str(e):
            print(f"Error: Port {PORT} is already in use.", file=sys.stderr)
            print("Try:", file=sys.stderr)
            print(f"  1. Stop the other program using port {PORT}", file=sys.stderr)
            print(f"  2. Change PORT in the code to a different number", file=sys.stderr)
            print(f"  3. Wait a few seconds and try again (port may be in TIME_WAIT state)", file=sys.stderr)
        else:
            print(f"OS Error: {e}", file=sys.stderr)
    except (ConnectionError, BrokenPipeError) as e:
        # Handle connection errors gracefully
        print(f"Connection error: {e}", file=sys.stderr)
        print("Client may have disconnected unexpectedly.")
    except socket.timeout:
        # Handle timeout errors (though we catch this in the recv() loop)
        print("Connection timed out.", file=sys.stderr)
    except KeyboardInterrupt:
        print("\nServer shutting down...")
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
    finally:
        # Clean up: close sockets
        # Note: client_socket might not exist if accept() failed
        try:
            close_sockets(client_socket, server_socket)
        except NameError:
            # client_socket doesn't exist yet, only close server_socket
            close_sockets(server_socket=server_socket)

if __name__ == "__main__":
    main()

"""
Exercise 1: Run this server
----------------------------
1. Save this file as lesson1_echo_server.py
2. Run: python3 lesson1_echo_server.py
3. In another terminal, use netcat to connect:
   nc 127.0.0.1 8080
4. Type messages and see them echoed back
5. Type 'quit' to disconnect

Exercise 2: Modify the server
-------------------------------
1. Add a command to shut down the server (e.g., send "SHUTDOWN")
2. Change the port number
3. Add a welcome message when client connects
4. Count and display number of messages received

Exercise 3: Error handling
---------------------------
1. Handle the case where port is already in use
2. Handle connection errors gracefully
3. Add timeout for recv() operations
"""

