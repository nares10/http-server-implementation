import socket
import os
import logging

# Configure logging
logging.basicConfig(
    filename='logs/server.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def parse_http_request(data):
    try:
        lines = data.split('\r\n')
        if not lines:
            logging.error("Empty request received")
            return None
        request_line = lines[0].split()
        if len(request_line) < 3:
            logging.error(f"Invalid request line: {request_line}")
            return None
        method, path, _ = request_line
        logging.info(f"Parsed request: {method} {path}")
        return {'method': method, 'path': path}
    except Exception as e:
        logging.error(f"Error parsing request: {e}")
        return None

def construct_http_response(request):
    if not request or request['method'] != 'GET':
        logging.warning(f"Invalid or non-GET request: {request}")
        return "HTTP/1.1 400 Bad Request\r\nContent-Type: text/plain\r\n\r\nInvalid Request".encode('utf-8')

    path = request['path']
    if path == '/':
        path = '/index.html'
    file_path = os.path.join('static', path.lstrip('/'))

    try:
        with open(file_path, 'rb') as f:
            content = f.read()
        content_type = 'text/html' if file_path.endswith('.html') else 'text/plain'
        logging.info(f"Serving file: {file_path}")
        response = (
            f"HTTP/1.1 200 OK\r\n"
            f"Content-Type: {content_type}\r\n"
            f"Content-Length: {len(content)}\r\n"
            f"\r\n"
        ).encode('utf-8') + content
        return response
    except FileNotFoundError:
        logging.error(f"File not found: {file_path}")
        return "HTTP/1.1 404 Not Found\r\nContent-Type: text/plain\r\n\r\nFile Not Found".encode('utf-8')
    except Exception as e:
        logging.error(f"Error serving file: {e}")
        return "HTTP/1.1 500 Internal Server Error\r\nContent-Type: text/plain\r\n\r\nServer Error".encode('utf-8')

def start_tcp_server(host='127.0.0.1', port=8080):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server_socket.bind((host, port))
        server_socket.listen(5)
        logging.info(f"Server started on {host}:{port}")
        print(f"Server listening on {host}:{port}")

        while True:
            client_socket, client_address = server_socket.accept()
            logging.info(f"Accepted connection from {client_address}")
            print(f"Accepted connection from {client_address}")
            data = client_socket.recv(1024).decode('utf-8')
            logging.debug(f"Raw request: {data}")
            request = parse_http_request(data)
            response = construct_http_response(request)
            client_socket.send(response)
            client_socket.close()
    except Exception as e:
        logging.error(f"Server error: {e}")
    finally:
        server_socket.close()

if __name__ == "__main__":
    # Ensure logs directory exists
    os.makedirs('logs', exist_ok=True)
    start_tcp_server()