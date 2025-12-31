#!/usr/bin/env python3
"""
Lesson 1: Production-Ready TCP Server
======================================

This demonstrates production server concepts:
- Async/await with asyncio (non-blocking I/O)
- Connection pooling
- Rate limiting
- Authentication
- Proper error handling and logging

Key Differences from Basic Server:
- Uses asyncio instead of threading (more efficient for I/O-bound tasks)
- Implements connection limits (pooling)
- Rate limits client requests
- Requires authentication before allowing communication
- Comprehensive logging and error handling
"""

# ============================================================================
# IMPORTS
# ============================================================================
import asyncio  # Python's async I/O library (similar to Java's CompletableFuture/Reactive Streams)
import socket
import logging  # Built-in logging framework (similar to Java's SLF4J/Log4j)
import time
import hashlib
from collections import defaultdict  # Dictionary with default factory (Java: Map with computeIfAbsent)
from datetime import datetime, timedelta

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
# Python's logging.basicConfig() sets up the root logger
# Java equivalent: LoggerFactory.getLogger() with appenders
logging.basicConfig(
    level=logging.INFO,  # Minimum log level (DEBUG < INFO < WARNING < ERROR < CRITICAL)
    # Format string with placeholders (similar to Java's MessageFormat or SLF4J's {} placeholders)
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    # Handlers define where logs go (Java: Appenders in Log4j)
    handlers=[
        logging.FileHandler('server.log'),  # Write to file (Java: FileAppender)
        logging.StreamHandler()             # Write to console (Java: ConsoleAppender)
    ]
)
# Get logger for this module (Java: Logger logger = LoggerFactory.getLogger(ClassName.class))
logger = logging.getLogger(__name__)  # __name__ is module name (like ClassName.class.getName())

# ============================================================================
# CONFIGURATION CONSTANTS
# ============================================================================
HOST = '127.0.0.1'
PORT = 8080

# Production settings
MAX_CONNECTIONS = 10  # Connection pool limit
RATE_LIMIT_REQUESTS = 10  # Max requests per time window
RATE_LIMIT_WINDOW = 60  # Time window in seconds
AUTH_TIMEOUT = 30  # Seconds to authenticate before disconnect

# Simple authentication (in production, use proper auth system)
# Dictionary literal (Java: Map.of() or HashMap initialization)
VALID_TOKENS = {
    'admin': '5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8',  # 'password'
    'user': 'ef92b778bafe771e89245b89ecbc08a44a4e166c06659911881f383d4473e1f1',  # 'secret'
}

# ============================================================================
# GLOBAL STATE (Connection Pool & Rate Limiting)
# ============================================================================
# Set to track active connections (Java: Set<SocketAddress> activeConnections = new HashSet<>())
# Python sets are hash-based, similar to Java's HashSet
active_connections = set()

# Rate limiting: track requests per client IP
# defaultdict automatically creates empty list if key doesn't exist
# Java equivalent: Map<String, List<Long>> clientRequests = new HashMap<>();
#   Then use: clientRequests.computeIfAbsent(ip, k -> new ArrayList<>()).add(timestamp)
# This is more concise than Java's Map.computeIfAbsent() pattern
client_requests = defaultdict(list)  # If key missing, creates [] automatically


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def hash_password(password: str) -> str:
    """
    Hash a password using SHA-256.
    
    Type hints: password: str means parameter is string
                 -> str means returns string
    Java equivalent: public String hashPassword(String password)
    
    Python type hints are optional (unlike Java's mandatory types)
    but help with IDE autocomplete and type checking tools (mypy).
    """
    # Method chaining: encode() returns bytes, then hexdigest() returns string
    # Java equivalent: MessageDigest.getInstance("SHA-256").digest(password.getBytes())
    return hashlib.sha256(password.encode()).hexdigest()


def check_rate_limit(client_ip: str) -> bool:
    """
    Check if client has exceeded rate limit using sliding window algorithm.
    Returns True if allowed, False if rate limited.
    
    This implements a sliding window rate limiter:
    - Tracks timestamps of requests per IP
    - Removes requests older than RATE_LIMIT_WINDOW
    - Checks if count exceeds RATE_LIMIT_REQUESTS
    
    Java equivalent would use:
    - Map<String, List<Long>> for tracking
    - Stream API for filtering: requests.stream().filter(...).collect(...)
    """
    now = time.time()  # Unix timestamp (seconds since epoch, as float)
    
    # ========================================================================
    # LIST COMPREHENSION (Advanced Python Syntax)
    # ========================================================================
    # This is a list comprehension - Python's concise way to filter/transform lists
    # Syntax: [expression for item in iterable if condition]
    #
    # Java equivalent (verbose):
    #   List<Long> filtered = new ArrayList<>();
    #   for (Long reqTime : clientRequests.get(clientIp)) {
    #       if (now - reqTime < RATE_LIMIT_WINDOW) {
    #           filtered.add(reqTime);
    #       }
    #   }
    #   clientRequests.put(clientIp, filtered);
    #
    # Java equivalent (with Streams - more similar):
    #   clientRequests.put(clientIp,
    #       clientRequests.get(clientIp).stream()
    #           .filter(reqTime -> now - reqTime < RATE_LIMIT_WINDOW)
    #           .collect(Collectors.toList()));
    #
    # Python's list comprehension is more concise and often faster than loops
    client_requests[client_ip] = [
        req_time  # Expression: what to include in new list
        for req_time in client_requests[client_ip]  # Iterate through existing list
        if now - req_time < RATE_LIMIT_WINDOW  # Condition: only keep if within window
    ]
    # This replaces the old list with a filtered version containing only recent requests
    
    # Check if limit exceeded
    # len() gets list length (Java: list.size())
    if len(client_requests[client_ip]) >= RATE_LIMIT_REQUESTS:
        # f-string: Python's string interpolation (Java: String.format() or MessageFormat)
        # f"..." allows embedding expressions in {} (Java: String.format("...%s...", var))
        logger.warning(f"Rate limit exceeded for {client_ip}")
        return False
    
    # Record this request by appending current timestamp
    # defaultdict ensures list exists, so we can directly append
    # Java: clientRequests.computeIfAbsent(clientIp, k -> new ArrayList<>()).add(now)
    client_requests[client_ip].append(now)
    return True


# ============================================================================
# ASYNC/AWAIT FUNCTIONS (Advanced Python Concurrency)
# ============================================================================
# async def declares an asynchronous function (coroutine)
# Java equivalent: CompletableFuture<T> or reactive streams (Project Reactor)
#
# Key differences:
# - Python async/await: Single-threaded event loop, cooperative multitasking
# - Java CompletableFuture: Can use thread pools, more explicit threading
# - Both handle I/O-bound operations efficiently without blocking threads
#
# async def means this function returns a coroutine object (not the actual result)
# You must await it to get the result, or use asyncio.run() to execute it

async def authenticate_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> tuple[bool, str]:
    """
    Authenticate client before allowing communication.
    Returns (success, username) tuple.
    
    Type hint: tuple[bool, str] means returns a tuple of (bool, string)
    Java equivalent: public Pair<Boolean, String> authenticateClient(...)
    or: public class AuthResult { boolean success; String username; }
    
    reader/writer are asyncio stream objects for non-blocking I/O
    Java equivalent: AsyncSocketChannel or NIO channels
    """
    # get_extra_info() gets socket metadata (like Java's Socket.getRemoteSocketAddress())
    client_address = writer.get_extra_info('peername')
    logger.info(f"Authenticating client from {client_address}")
    
    try:
        # ====================================================================
        # ASYNC I/O OPERATIONS
        # ====================================================================
        # writer.write() is non-blocking (buffers data)
        # await writer.drain() waits until buffer is flushed (like Java's flush())
        # Java equivalent: channel.write(buffer).thenCompose(v -> channel.flush())
        auth_prompt = b"Enter username: "  # b"" creates bytes literal (Java: "".getBytes())
        writer.write(auth_prompt)
        await writer.drain()  # Wait for write to complete (non-blocking)
        
        # ====================================================================
        # ASYNC WITH TIMEOUT
        # ====================================================================
        # asyncio.wait_for() adds timeout to async operation
        # Java equivalent: CompletableFuture.orTimeout(timeout, TimeUnit.SECONDS)
        # or: Future.get(timeout, TimeUnit.SECONDS) with timeout exception
        #
        # await suspends execution until operation completes (like Java's .get() or .join())
        # But unlike Java's blocking .get(), await allows other coroutines to run
        username_data = await asyncio.wait_for(reader.read(1024), timeout=AUTH_TIMEOUT)
        
        # Early return pattern (Java: if (condition) return value;)
        if not username_data:  # Empty bytes means connection closed
            return False, ""  # Tuple unpacking: returns (bool, str)
        
        # Method chaining: decode bytes to string, then strip whitespace
        # Java: new String(bytes, StandardCharsets.UTF_8).trim()
        username = username_data.decode('utf-8').strip()
        
        # Request password (same pattern as username)
        password_prompt = b"Enter password: "
        writer.write(password_prompt)
        await writer.drain()
        
        password_data = await asyncio.wait_for(reader.read(1024), timeout=AUTH_TIMEOUT)
        if not password_data:
            return False, ""
        
        password = password_data.decode('utf-8').strip()
        password_hash = hash_password(password)
        
        # ====================================================================
        # DICTIONARY LOOKUP WITH 'in' OPERATOR
        # ====================================================================
        # Python's 'in' operator checks membership (Java: map.containsKey(key))
        # Python: if key in dict (checks existence)
        # Java: if (map.containsKey(key))
        #
        # Python's chained comparisons: 'and' operator
        # Java: if (map.containsKey(key) && map.get(key).equals(value))
        if username in VALID_TOKENS and VALID_TOKENS[username] == password_hash:
            logger.info(f"Authentication successful for {username} from {client_address}")
            writer.write(b"Authentication successful!\n")
            await writer.drain()
            return True, username  # Return tuple (success=True, username)
        else:
            logger.warning(f"Authentication failed for {username} from {client_address}")
            writer.write(b"Authentication failed. Disconnecting.\n")
            await writer.drain()
            return False, ""  # Return tuple (success=False, empty username)
            
    except asyncio.TimeoutError:
        # Exception handling (Java: catch (TimeoutException e))
        # Python's exception hierarchy is simpler than Java's checked/unchecked
        logger.warning(f"Authentication timeout for {client_address}")
        writer.write(b"Authentication timeout. Disconnecting.\n")
        await writer.drain()
        return False, ""
    except Exception as e:
        # Catch-all exception handler (Java: catch (Exception e))
        # Python doesn't have checked exceptions like Java
        logger.error(f"Authentication error for {client_address}: {e}")
        return False, ""


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    """
    Handle a single client connection with production features.
    
    This is the main handler coroutine that runs for each client.
    Java equivalent: CompletableFuture<Void> handleClient(AsyncSocketChannel channel)
    or a method in a reactive stream chain.
    
    Unlike threading where each client gets a thread, here each client
    gets a coroutine that cooperatively yields control during I/O operations.
    """
    client_address = writer.get_extra_info('peername')
    
    # ========================================================================
    # TERNARY-LIKE EXPRESSION (Conditional Expression)
    # ========================================================================
    # Python: value_if_true if condition else value_if_false
    # Java: condition ? value_if_true : value_if_false
    # This extracts IP from tuple, or uses "unknown" if address is None
    client_ip = client_address[0] if client_address else "unknown"
    # Java: String clientIp = clientAddress != null ? clientAddress.getAddress() : "unknown";
    
    # ========================================================================
    # CONNECTION POOLING: Check capacity
    # ========================================================================
    # len() gets set size (Java: set.size())
    if len(active_connections) >= MAX_CONNECTIONS:
        logger.warning(f"Max connections ({MAX_CONNECTIONS}) reached. Rejecting {client_address}")
        writer.write(b"Server at capacity. Please try again later.\n")
        await writer.drain()
        writer.close()
        await writer.wait_closed()  # Wait for close to complete
        return  # Early return (Java: return;)
    
    # Add to connection pool
    # Set.add() adds element (Java: set.add(element))
    active_connections.add(client_address)
    logger.info(f"Client connected from {client_address} (Total connections: {len(active_connections)})")
    
    try:
        # ====================================================================
        # TUPLE UNPACKING FROM ASYNC FUNCTION
        # ====================================================================
        # authenticate_client() returns tuple (bool, str)
        # Python can unpack tuples directly: a, b = function()
        # Java equivalent: 
        #   AuthResult result = authenticateClient(...);
        #   boolean authenticated = result.success;
        #   String username = result.username;
        authenticated, username = await authenticate_client(reader, writer)
        
        # Early return if authentication failed
        if not authenticated:  # Python: 'not' is boolean negation (Java: !)
            logger.info(f"Client {client_address} failed authentication")
            return
        
        # ====================================================================
        # F-STRING FORMATTING WITH EXPRESSIONS
        # ====================================================================
        # f-strings allow embedding Python expressions in {}
        # Java: String.format("Welcome, %s! You are connected.\n", username)
        # or: "Welcome, " + username + "! You are connected.\n"
        welcome_msg = f"Welcome, {username}! You are connected.\n"
        welcome_msg += f"Server info: {len(active_connections)}/{MAX_CONNECTIONS} connections\n"
        welcome_msg += "Type 'quit' to disconnect.\n"
        writer.write(welcome_msg.encode('utf-8'))
        await writer.drain()
        
        # ====================================================================
        # MAIN COMMUNICATION LOOP
        # ====================================================================
        while True:  # Infinite loop (Java: while (true))
            try:
                # Read data with timeout (300 seconds = 5 minutes)
                # await suspends this coroutine until data arrives or timeout
                # Other coroutines can run during this wait (cooperative multitasking)
                data = await asyncio.wait_for(reader.read(1024), timeout=300)
                
                # Check if connection closed (empty bytes)
                if not data:  # Python: empty collection is falsy (Java: data.isEmpty())
                    logger.info(f"Client {username} ({client_address}) disconnected")
                    break  # Exit loop (Java: break;)
                
                # ============================================================
                # RATE LIMITING CHECK
                # ============================================================
                # Call synchronous function from async context (allowed in Python)
                # Java: You'd typically make this async too or use blocking call
                if not check_rate_limit(client_ip):
                    error_msg = f"Rate limit exceeded. Max {RATE_LIMIT_REQUESTS} requests per {RATE_LIMIT_WINDOW} seconds.\n"
                    writer.write(error_msg.encode('utf-8'))
                    await writer.drain()
                    continue  # Skip to next iteration (Java: continue;)
                
                # Process message
                message = data.decode('utf-8').strip()
                # datetime.now() gets current time (Java: LocalDateTime.now() or Instant.now())
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                logger.info(f"[{username}@{client_address}] {message}")
                
                # Check for quit command
                # .lower() converts to lowercase (Java: message.toLowerCase())
                if message.lower() == 'quit':
                    logger.info(f"Client {username} ({client_address}) requested disconnect")
                    writer.write(b"Goodbye!\n")
                    await writer.drain()
                    break
                
                # Echo back with metadata
                response = f"[{timestamp}] Echo: {message}\n"
                writer.write(response.encode('utf-8'))
                await writer.drain()
                
            except asyncio.TimeoutError:
                # Timeout exception (Java: TimeoutException)
                logger.info(f"Client {username} ({client_address}) timed out")
                writer.write(b"Connection timeout. Disconnecting.\n")
                await writer.drain()
                break
            except Exception as e:
                # ============================================================
                # LOGGING WITH EXCEPTION INFO
                # ============================================================
                # exc_info=True includes full stack trace in log
                # Java: logger.error("message", exception) automatically includes stack trace
                logger.error(f"Error handling client {username} ({client_address}): {e}", exc_info=True)
                break
                
    except Exception as e:
        # Outer exception handler for unexpected errors
        logger.error(f"Unexpected error with client {client_address}: {e}", exc_info=True)
    finally:
        # ====================================================================
        # FINALLY BLOCK (Resource Cleanup)
        # ====================================================================
        # Python's finally works like Java's finally block
        # Always executes, even if exception occurs
        # Java: try { ... } catch (...) { ... } finally { cleanup(); }
        
        # Remove from connection pool
        # set.discard() removes element if present (doesn't error if missing)
        # Java: set.remove() throws exception if missing, or use set.removeIf(...)
        active_connections.discard(client_address)
        logger.info(f"Client {client_address} disconnected (Total connections: {len(active_connections)})")
        
        # Clean up socket
        writer.close()
        await writer.wait_closed()  # Wait for close to complete


# ============================================================================
# MAIN ASYNC FUNCTION
# ============================================================================
async def main():
    """
    Main server function using asyncio.
    
    This is the entry point for the async server.
    Java equivalent: public static CompletableFuture<Void> main(String[] args)
    or using reactive frameworks like Spring WebFlux.
    """
    logger.info(f"Starting production server on {HOST}:{PORT}")
    logger.info(f"Max connections: {MAX_CONNECTIONS}")
    logger.info(f"Rate limit: {RATE_LIMIT_REQUESTS} requests per {RATE_LIMIT_WINDOW} seconds")
    
    try:
        # ====================================================================
        # ASYNC SERVER CREATION
        # ====================================================================
        # asyncio.start_server() creates an async TCP server
        # Java equivalent: AsynchronousServerSocketChannel.open().bind(...)
        # Returns a Server object (similar to ServerSocket in Java)
        #
        # handle_client is passed as callback - will be called for each connection
        # Java: serverSocketChannel.accept(null, new CompletionHandler<...> { ... })
        server = await asyncio.start_server(
            handle_client,  # Callback function for new connections
            HOST,
            PORT
        )
        
        # ====================================================================
        # ITERATING OVER SERVER SOCKETS
        # ====================================================================
        # server.sockets is a collection of socket objects
        # Python's 'for' loop iterates over any iterable
        # Java: for (Socket socket : server.getSockets()) { ... }
        for sock in server.sockets:
            # Set socket option (Java: socket.setOption(StandardSocketOptions.SO_REUSEADDR, true))
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        # Get server address from first socket
        # [0] gets first element (Java: sockets.get(0))
        addr = server.sockets[0].getsockname()
        logger.info(f"Production server listening on {addr}")
        logger.info("Press Ctrl+C to stop")
        print("-" * 60)  # String multiplication: "-" repeated 60 times (Java: "-".repeat(60))
        
        # ====================================================================
        # ASYNC CONTEXT MANAGER
        # ====================================================================
        # async with is Python's async context manager
        # Java equivalent: try-with-resources with AutoCloseable
        #   try (Server server = ...) { ... }
        #
        # async with ensures server is properly closed even if exception occurs
        # Similar to Java's try-with-resources automatic cleanup
        async with server:
            # serve_forever() runs until server is closed
            # Java: while (running) { accept connections... }
            await server.serve_forever()
            
    except OSError as e:
        # ====================================================================
        # EXCEPTION WITH CONDITIONAL HANDLING
        # ====================================================================
        # Python can check exception attributes directly
        # Java: if (e instanceof SocketException && e.getMessage().contains("..."))
        if e.errno == 98 or "Address already in use" in str(e):
            # errno 98 is "Address already in use" on Linux
            logger.error(f"Port {PORT} is already in use. Try a different port.")
        else:
            logger.error(f"OS Error: {e}")
        sys.exit(1)  # Exit with error code (Java: System.exit(1))
    except KeyboardInterrupt:
        # Ctrl+C interrupt (Java: Signal handling or shutdown hook)
        logger.info("\nServer shutting down...")
    except Exception as e:
        # Catch-all for unexpected errors
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)
    finally:
        # Cleanup code
        logger.info("Server stopped")


# ============================================================================
# ENTRY POINT
# ============================================================================
if __name__ == "__main__":
    # ========================================================================
    # __name__ == "__main__" PATTERN
    # ========================================================================
    # Python idiom: only run code if script is executed directly (not imported)
    # Java equivalent: public static void main(String[] args) { ... }
    #
    # When file is run: __name__ == "__main__"
    # When imported: __name__ == "module_name"
    import sys
    
    try:
        # ====================================================================
        # ASYNCIO.RUN() - ENTRY POINT FOR ASYNC CODE
        # ====================================================================
        # asyncio.run() creates event loop, runs coroutine, then closes loop
        # Java equivalent: 
        #   CompletableFuture<Void> future = main();
        #   future.join(); // blocks until complete
        #
        # Or with reactive frameworks:
        #   Flux.from(...).subscribe();
        #
        # asyncio.run() is the modern way (Python 3.7+)
        # Old way: loop = asyncio.get_event_loop(); loop.run_until_complete(main())
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server shutdown complete")

"""
Exercise 1: Test the Production Server
---------------------------------------
1. Run: python3 lesson1_production_server.py
2. Connect with: python3 lesson1_echo_client.py
3. Try authentication:
   - Username: admin, Password: password
   - Username: user, Password: secret
4. Try sending multiple messages quickly (test rate limiting)
5. Open multiple connections (test connection pooling)

Exercise 2: Enhance Authentication
------------------------------------
1. Add token-based authentication
2. Implement session management
3. Add password complexity requirements
4. Implement account lockout after failed attempts

Exercise 3: Improve Rate Limiting
----------------------------------
1. Implement different rate limits per user type
2. Add sliding window rate limiting
3. Implement rate limit headers/responses
4. Add rate limit bypass for admin users

Exercise 4: Monitoring and Metrics
-----------------------------------
1. Add connection metrics (total connections, peak connections)
2. Track request rates per client
3. Log slow requests
4. Add health check endpoint

Exercise 5: Security Enhancements
----------------------------------
1. Add TLS/SSL encryption
2. Implement IP whitelisting/blacklisting
3. Add request size limits
4. Implement input validation and sanitization

Production Notes:
-----------------
- This example uses asyncio for better I/O performance
- Connection pooling prevents resource exhaustion
- Rate limiting prevents abuse
- Authentication secures the service
- Logging helps with debugging and monitoring
- Error handling ensures graceful degradation

For real production:
- Use proper authentication (OAuth, JWT, etc.)
- Use database for user management
- Implement proper logging (structured logging, log rotation)
- Add monitoring (Prometheus, Grafana)
- Use reverse proxy (nginx) for SSL termination
- Implement graceful shutdown
- Add health checks and readiness probes
"""
