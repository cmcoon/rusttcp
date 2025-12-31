#!/usr/bin/env python3
"""
Lesson 2: HTTP Client
=====================

This client manually constructs HTTP requests and parses HTTP responses.
It demonstrates how HTTP works at the protocol level.

HTTP Request Format:
-------------------
METHOD /path HTTP/1.1\r\n
Header-Name: Header-Value\r\n
Header-Name: Header-Value\r\n
\r\n
Body content here

HTTP Response Format:
--------------------
HTTP/1.1 STATUS_CODE Status_Text\r\n
Header-Name: Header-Value\r\n
Header-Name: Header-Value\r\n
\r\n
Body content here

Note: \r\n is CRLF (Carriage Return + Line Feed) - the HTTP line ending
"""

import socket
import sys
from urllib.parse import urlparse

def parse_url(url):
    """
    Parse URL into components.
    
    Args:
        url: Full URL (e.g., "http://example.com:8080/path?query=value")
        
    Returns:
        dict with 'scheme', 'hostname', 'port', 'path'
    """
    parsed = urlparse(url)
    
    # Default port based on scheme
    port = parsed.port
    if not port:
        port = 80 if parsed.scheme == 'http' else 443
    
    return {
        'hostname': parsed.hostname,
        'port': port,
        'path': parsed.path or '/',
        'query': parsed.query
    }

def create_http_request(method, path, host, headers=None, body=None):
    """
    Create HTTP request string.
    
    Args:
        method: HTTP method (GET, POST, etc.)
        path: Request path (e.g., "/index.html")
        host: Host header value
        headers: Optional dict of additional headers
        body: Optional request body
        
    Returns:
        HTTP request as bytes
    """
    # Request line
    request_lines = [f"{method} {path} HTTP/1.1"]
    
    # Required headers
    request_lines.append(f"Host: {host}")
    request_lines.append("User-Agent: Python-HTTP-Client/1.0")
    request_lines.append("Connection: close")  # Close after response
    
    # Add custom headers
    if headers:
        for key, value in headers.items():
            request_lines.append(f"{key}: {value}")
    
    # Add Content-Length if body exists
    if body:
        body_bytes = body.encode('utf-8') if isinstance(body, str) else body
        request_lines.append(f"Content-Length: {len(body_bytes)}")
    
    # Blank line separates headers from body
    request_lines.append("")
    
    # Add body if present
    if body:
        request_lines.append(body if isinstance(body, str) else body.decode('utf-8'))
    
    # Join with CRLF (\r\n) - HTTP standard line ending
    request_str = '\r\n'.join(request_lines)
    return request_str.encode('utf-8')

def parse_http_response(response_data):
    """
    Parse HTTP response into components.
    
    Args:
        response_data: Raw HTTP response as bytes
        
    Returns:
        dict with 'status_code', 'status_text', 'headers', 'body'
    """
    # Decode bytes to string
    response_str = response_data.decode('utf-8', errors='ignore')
    
    # Split into lines
    lines = response_str.split('\r\n')
    
    # Parse status line (first line)
    # Example: "HTTP/1.1 200 OK"
    status_line = lines[0]
    parts = status_line.split(' ', 2)
    
    version = parts[0]  # HTTP/1.1
    status_code = int(parts[1])  # 200
    status_text = parts[2] if len(parts) > 2 else ''  # OK
    
    # Parse headers
    headers = {}
    body_start = 1
    
    for i, line in enumerate(lines[1:], start=1):
        if line == '':
            body_start = i + 1
            break
        if ':' in line:
            key, value = line.split(':', 1)
            headers[key.strip().lower()] = value.strip()
    
    # Parse body
    body = '\r\n'.join(lines[body_start:]) if body_start < len(lines) else ''
    
    return {
        'version': version,
        'status_code': status_code,
        'status_text': status_text,
        'headers': headers,
        'body': body
    }

def http_request(url, method='GET', headers=None, body=None):
    """
    Make HTTP request and return response.
    
    Args:
        url: Full URL (e.g., "http://example.com:8080/path")
        method: HTTP method (GET, POST, etc.)
        headers: Optional dict of headers
        body: Optional request body
        
    Returns:
        Parsed HTTP response dictionary
    """
    # Parse URL
    url_parts = parse_url(url)
    
    # Create socket and connect
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        print(f"Connecting to {url_parts['hostname']}:{url_parts['port']}...")
        client_socket.connect((url_parts['hostname'], url_parts['port']))
        
        # Build path with query string
        path = url_parts['path']
        if url_parts['query']:
            path += '?' + url_parts['query']
        
        # Create and send HTTP request
        request = create_http_request(
            method, path, url_parts['hostname'], headers, body
        )
        
        print(f"\nSending {method} request to {path}...")
        print("-" * 50)
        client_socket.send(request)
        
        # Receive response
        # Note: Real HTTP clients handle chunked encoding, keep-alive, etc.
        # For simplicity, we'll read until connection closes
        response_data = b''
        while True:
            chunk = client_socket.recv(4096)
            if not chunk:
                break
            response_data += chunk
        
        # Parse response
        response = parse_http_response(response_data)
        return response
        
    finally:
        client_socket.close()

def main():
    """
    Main function - interactive HTTP client.
    """
    if len(sys.argv) > 1:
        # Command-line mode
        url = sys.argv[1]
        method = sys.argv[2] if len(sys.argv) > 2 else 'GET'
        
        response = http_request(url, method)
        
        print(f"\nResponse: {response['version']} {response['status_code']} {response['status_text']}")
        print("\nHeaders:")
        for key, value in response['headers'].items():
            print(f"  {key}: {value}")
        print("\nBody:")
        print(response['body'])
        
    else:
        # Interactive mode
        print("HTTP Client - Interactive Mode")
        print("Enter URLs to fetch (or 'quit' to exit)")
        print("Example: http://127.0.0.1:8080/hello")
        print("-" * 50)
        
        while True:
            try:
                url = input("\nURL: ").strip()
                
                if url.lower() == 'quit':
                    break
                
                if not url.startswith('http://'):
                    print("Error: URL must start with http://")
                    continue
                
                response = http_request(url)
                
                print(f"\n{response['version']} {response['status_code']} {response['status_text']}")
                print("\nHeaders:")
                for key, value in response['headers'].items():
                    print(f"  {key}: {value}")
                print("\nBody:")
                print(response['body'][:500])  # Print first 500 chars
                if len(response['body']) > 500:
                    print("... (truncated)")
                    
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()

"""
Exercise 1: Test the HTTP client
---------------------------------
1. Start the HTTP server: python3 lesson2_http_server.py
2. Run client: python3 lesson2_http_client.py
3. Enter: http://127.0.0.1:8080/
4. Try different URLs: /hello, /time

Exercise 2: Command-line usage
------------------------------
python3 lesson2_http_client.py http://127.0.0.1:8080/hello

Exercise 3: Add POST support
-----------------------------
1. Add command-line option for POST method
2. Add option to send JSON data
3. Add option to send form data

Exercise 4: Enhance response handling
--------------------------------------
1. Handle chunked transfer encoding
2. Handle redirects (3xx status codes)
3. Handle cookies
4. Pretty-print JSON responses

Example: POST request
---------------------
# Modify main() to accept POST with body
response = http_request(
    "http://127.0.0.1:8080/echo",
    method="POST",
    headers={"Content-Type": "application/x-www-form-urlencoded"},
    body="message=Hello from client"
)
"""

