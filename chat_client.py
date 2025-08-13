#       Kushal Eshwar 
#       KEG22E

import socket
import sys
import threading
import signal
import select  # Import the select module

# Constants
# HOST = 'localhost'
# PORT = 12345
BUFFER_SIZE = 1024

username = input("Enter your username: ")
print(username)
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((sys.argv[1], int(sys.argv[2])))
def sigint_handler(signum, frame):
    print("Client is shutting down...")
    client_socket.close()
    sys.exit(0)

signal.signal(signal.SIGINT, sigint_handler)
client_socket.send(username.encode('utf-8'))

while True:
    sockets_list = [sys.stdin, client_socket]
    readable, _, _ = select.select(sockets_list, [], [])

    for sock in readable:
        if sock == client_socket:
            message = sock.recv(BUFFER_SIZE)
            if not message:
                print("Server disconnected.")
                sys.exit(0)
            else:
                print(message.decode('utf-8'))
        else:
            message = sys.stdin.readline()
            client_socket.send(message.encode('utf-8'))