#!/usr/bin/env python3
"""
Lesson 1: Multi-Client TCP Server
==================================

This server can handle multiple clients simultaneously using threading.
Each client connection runs in its own thread, allowing concurrent connections.

Why threading?
- Without threading: Server handles one client at a time (blocking)
- With threading: Server can handle multiple clients concurrently
- Alternative: Use async/await (covered in Rust lessons)

Threading Basics:
- Thread: A separate flow of execution within a process
- Main thread: Handles accepting new connections
- Worker threads: Handle individual client connections
"""

import socket
import threading
import sys
from datetime import datetime

# Configuration
HOST = '127.0.0.1'
PORT = 8080

# Thread-safe counter for client IDs
client_counter = 0
client_lock = threading.Lock()

def handle_client(client_socket, client_address, client_id):
    """
    Handle communication with a single client.
    
    Args:
        client_socket: Socket connected to the client
        client_address: Tuple of (IP, port) of client
        client_id: Unique ID for this client
    """
    try:
        print(f"[Client {client_id}] Connected from {client_address}")
        
        # Send welcome message
        welcome_msg = f"Welcome! You are client #{client_id}\n"
        client_socket.send(welcome_msg.encode('utf-8'))
        
        # Communication loop
        while True:
            # Receive data from client
            data = client_socket.recv(1024)
            
            # If no data, client closed connection
            if not data:
                print(f"[Client {client_id}] Disconnected")
                break
            
            # Decode and process message
            message = data.decode('utf-8').strip()
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            print(f"[{timestamp}] Client {client_id}: {message}")
            
            # Echo back with client ID
            response = f"[Echo] Client {client_id}: {message}\n"
            client_socket.send(response.encode('utf-8'))
            
            # Check for quit command
            if message.lower() == 'quit':
                print(f"[Client {client_id}] Requested disconnect")
                break
        
    except Exception as e:
        print(f"[Client {client_id}] Error: {e}", file=sys.stderr)
    finally:
        # Clean up
        client_socket.close()
        print(f"[Client {client_id}] Connection closed")

def main():
    """
    Main server function that accepts connections and spawns threads.
    """
    global client_counter
    
    # Create server socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        # Bind and listen
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        
        print(f"Multi-client echo server listening on {HOST}:{PORT}")
        print("Waiting for connections...")
        print("(Press Ctrl+C to stop)")
        print("-" * 50)
        
        # Main accept loop
        while True:
            # Accept new connection (blocks until client connects)
            client_socket, client_address = server_socket.accept()
            
            # Get next client ID (thread-safe)
            with client_lock:
                client_counter += 1
                current_client_id = client_counter
            
            # Create thread to handle this client
            # target: function to run in thread
            # args: arguments to pass to function
            # daemon=True: thread dies when main program exits
            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address, current_client_id),
                daemon=True
            )
            
            # Start the thread
            client_thread.start()
            print(f"Started thread for client {current_client_id}")
            
    except KeyboardInterrupt:
        print("\nServer shutting down...")
    except Exception as e:
        print(f"Server error: {e}", file=sys.stderr)
    finally:
        server_socket.close()
        print("Server stopped")

if __name__ == "__main__":
    main()

"""
Exercise 1: Test multi-client server
-------------------------------------
1. Run: python3 lesson1_multi_client_server.py
2. Open multiple terminals
3. In each terminal, run: python3 lesson1_echo_client.py
   OR use netcat: nc 127.0.0.1 8080
4. Send messages from multiple clients simultaneously
5. Observe that all clients are handled concurrently

Exercise 2: Enhance the server
-------------------------------
1. Add a command to list all connected clients
2. Add a command to send messages to specific clients
3. Add a chat room feature (broadcast messages to all clients)
4. Track and display connection statistics

Exercise 3: Alternative approaches
-----------------------------------
1. Research select() or selectors module (non-threading approach)
2. Research asyncio (async/await approach)
3. Compare performance: threading vs select vs asyncio

Note: For production servers, consider:
- Using asyncio or async frameworks
- Connection pooling
- Rate limiting
- Authentication
- Proper error handling and logging
"""

