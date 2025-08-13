# Kushal Eshwar
# KEG22E

import socket
import select
import signal
import sys

HOST = 'localhost'
BUFFER_SIZE = 1024

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, 0))
server_socket.listen(5)

client_usernames = {}  # Maps client_socket to username
clients = [server_socket]
PORT = server_socket.getsockname()
print("Chat server is running on {}:{}".format(HOST, PORT))

def broadcast(sender_socket, message):
    for sock_value in clients:
        if sock_value != server_socket and sock_value != sender_socket:
            try:
                username = client_usernames[sender_socket]
                full_message = username + ": " + message.decode('utf-8')
                sock_value.send(full_message.encode('utf-8'))
            except Exception as e:
                print(e)
                remove_client_method(sock_value)  # Handle disconnection gracefully

def remove_client_method(client_socket):
    username = client_usernames.get(client_socket, "Unknown")
    print("Client " + username + " disconnected")
    del client_usernames[client_socket]
    clients.remove(client_socket)
    client_socket.close()

def sigint_handler(signum, frame):
    print("Server is shutting down...")
    for client_socket in clients[1:]:  # Skip the server socket
        remove_client_method(client_socket)
    server_socket.close()
    sys.exit(0)

signal.signal(signal.SIGINT, sigint_handler)

while True:
    readable, _, _ = select.select(clients, [], [])

    for sock_value in readable:
        if sock_value == server_socket:
            client_socket, client_address = server_socket.accept()
            clients.append(client_socket)
            print("Client " + str(client_address) + " connected")
            
            username = client_socket.recv(BUFFER_SIZE).decode('utf-8')
            client_usernames[client_socket] = username
            
            broadcast(client_socket, "Welcome to the chatroom!".encode('utf-8'))

        else:
            try:
                data = sock_value.recv(BUFFER_SIZE)
                if data:
                    broadcast(sock_value, data)
                else:
                    remove_client_method(sock_value)
            except Exception as e:
                print(e)
                remove_client_method(sock_value)  # Handle disconnection gracefully
