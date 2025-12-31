#!/usr/bin/env python3
"""
Lesson 2: Basic HTTP Server
============================

HTTP (HyperText Transfer Protocol) is an application-layer protocol
that runs on top of TCP. This server implements a minimal HTTP server
that can handle GET and POST requests.

HTTP Basics:
- Request: Client sends request to server
  Format: METHOD /path HTTP/1.1\r\nHeaders\r\n\r\nBody
- Response: Server sends response to client
  Format: HTTP/1.1 STATUS_CODE Status_Text\r\nHeaders\r\n\r\nBody
- Methods: GET (retrieve), POST (send data), PUT, DELETE, etc.
- Status Codes: 200 (OK), 404 (Not Found), 500 (Error), etc.

HTTP vs TCP:
- TCP: Low-level, handles connection and data transfer
- HTTP: High-level, defines request/response format
- HTTP uses TCP as its transport layer
"""

import socket
import sys
from urllib.parse import urlparse, parse_qs
from datetime import datetime

HOST = '127.0.0.1'
PORT = 8080

def parse_http_request(request_data):
    """
    Parse HTTP request into components.
    
    Args:
        request_data: Raw HTTP request as bytes
        
    Returns:
        dict with 'method', 'path', 'headers', 'body'
    """
    # Decode bytes to string
    request_str = request_data.decode('utf-8')
    
    # Split request into lines
    lines = request_str.split('\r\n')
    
    # Parse request line (first line)
    # Example: "GET /index.html HTTP/1.1"
    request_line = lines[0]
    parts = request_line.split(' ', 2)
    
    method = parts[0]  # GET, POST, etc.
    path = parts[1]    # /index.html
    version = parts[2] if len(parts) > 2 else 'HTTP/1.1'
    
    # Parse headers (everything between request line and blank line)
    headers = {}
    body_start = 1
    
    for i, line in enumerate(lines[1:], start=1):
        if line == '':
            body_start = i + 1
            break
        if ':' in line:
            key, value = line.split(':', 1)
            headers[key.strip().lower()] = value.strip()
    
    # Parse body (everything after blank line)
    body = '\r\n'.join(lines[body_start:]) if body_start < len(lines) else ''
    
    return {
        'method': method,
        'path': path,
        'version': version,
        'headers': headers,
        'body': body
    }

def create_http_response(status_code, status_text, body, content_type='text/html'):
    """
    Create HTTP response string.
    
    Args:
        status_code: HTTP status code (200, 404, etc.)
        status_text: Status text ("OK", "Not Found", etc.)
        body: Response body content
        content_type: Content-Type header value
        
    Returns:
        HTTP response as bytes
    """
    # Build response
    response_lines = [
        f"HTTP/1.1 {status_code} {status_text}",
        f"Content-Type: {content_type}",
        f"Content-Length: {len(body.encode('utf-8'))}",
        f"Server: Python-HTTP-Server/1.0",
        f"Date: {datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S GMT')}",
        "",  # Blank line separates headers from body
        body
    ]
    
    response_str = '\r\n'.join(response_lines)
    return response_str.encode('utf-8')

def handle_request(request):
    """
    Handle HTTP request and generate response.
    
    Args:
        request: Parsed request dictionary
        
    Returns:
        HTTP response as bytes
    """
    method = request['method']
    path = request['path']
    
    print(f"{method} {path}")
    
    # Handle GET requests
    if method == 'GET':
        if path == '/' or path == '/index.html':
            body = """
            <!DOCTYPE html>
            <html>
            <head><title>Hello from HTTP Server</title></head>
            <body>
                <h1>Welcome to the HTTP Server!</h1>
                <p>This is a simple HTTP server built with Python.</p>
                <h2>Available Endpoints:</h2>
                <ul>
                    <li><a href="/">/</a> - Home page</li>
                    <li><a href="/hello">/hello</a> - Hello message</li>
                    <li><a href="/time">/time</a> - Current time</li>
                </ul>
                <h2>Try POST:</h2>
                <form method="POST" action="/echo">
                    <input type="text" name="message" placeholder="Enter message">
                    <button type="submit">Send</button>
                </form>
            </body>
            </html>
            """
            return create_http_response(200, "OK", body)
        
        elif path == '/hello':
            body = "<h1>Hello, World!</h1><p>This is the /hello endpoint.</p>"
            return create_http_response(200, "OK", body)
        
        elif path == '/time':
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            body = f"<h1>Current Time</h1><p>{current_time}</p>"
            return create_http_response(200, "OK", body)
        
        else:
            # 404 Not Found
            body = f"""
            <h1>404 Not Found</h1>
            <p>The requested path '{path}' was not found on this server.</p>
            """
            return create_http_response(404, "Not Found", body)
    
    # Handle POST requests
    elif method == 'POST':
        if path == '/echo':
            # Echo back the POST body
            body_content = request['body']
            body = f"""
            <h1>Echo Response</h1>
            <p>You sent: {body_content}</p>
            <a href="/">Back to home</a>
            """
            return create_http_response(200, "OK", body)
        else:
            body = f"<h1>404 Not Found</h1><p>POST to '{path}' not handled.</p>"
            return create_http_response(404, "Not Found", body)
    
    # Handle unsupported methods
    else:
        body = f"<h1>405 Method Not Allowed</h1><p>Method '{method}' not supported.</p>"
        return create_http_response(405, "Method Not Allowed", body)

def handle_client(client_socket, client_address):
    """
    Handle HTTP client connection.
    """
    try:
        # Receive HTTP request
        # HTTP requests can be large, so we might need multiple recv() calls
        # For simplicity, we'll assume request fits in one recv()
        request_data = client_socket.recv(4096)
        
        if not request_data:
            return
        
        # Parse request
        request = parse_http_request(request_data)
        
        # Generate response
        response = handle_request(request)
        
        # Send response
        client_socket.send(response)
        
    except Exception as e:
        print(f"Error handling request: {e}", file=sys.stderr)
        error_response = create_http_response(
            500, "Internal Server Error",
            f"<h1>500 Error</h1><p>{str(e)}</p>"
        )
        client_socket.send(error_response)
    finally:
        client_socket.close()

def main():
    """
    Main HTTP server function.
    """
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        
        print(f"HTTP Server running on http://{HOST}:{PORT}")
        print("Open in browser or use: curl http://127.0.0.1:8080")
        print("(Press Ctrl+C to stop)")
        print("-" * 50)
        
        while True:
            client_socket, client_address = server_socket.accept()
            print(f"Connection from {client_address}")
            
            # Handle client (single-threaded for simplicity)
            # For production, use threading or async
            handle_client(client_socket, client_address)
            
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
Exercise 1: Test the HTTP server
--------------------------------
1. Run: python3 lesson2_http_server.py
2. Open browser: http://127.0.0.1:8080
3. Try different endpoints: /hello, /time
4. Use curl: curl http://127.0.0.1:8080

Exercise 2: Add features
-------------------------
1. Serve static files (HTML, CSS, images)
2. Add query parameter parsing (?name=value)
3. Add JSON response support
4. Add logging of requests

Exercise 3: Enhance POST handling
----------------------------------
1. Parse form data properly
2. Handle JSON POST requests
3. Add file upload support
4. Validate input data

Example: Using curl to test
----------------------------
# GET request
curl http://127.0.0.1:8080/hello

# POST request
curl -X POST http://127.0.0.1:8080/echo -d "message=Hello"

# View headers
curl -v http://127.0.0.1:8080/
"""

