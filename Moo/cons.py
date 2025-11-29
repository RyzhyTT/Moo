import socket
import threading

class Messenger:
    def __init__(self):
        self.host = None
        self.port = None
        self.server_socket = None
        self.client_socket = None
        self.is_server = False
        self.running = True

    def create_server(self, host, port):
        try:
            self.host = host
            self.port = int(port)
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(1)
            self.is_server = True
            print(f"Server started on {self.host}:{self.port}")
            threading.Thread(target=self.accept_connections).start()
        except Exception as e:
            print(f"Could not create server: {e}")

    def connect_to_server(self, host, port):
        try:
            self.host = host
            self.port = int(port)
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            print(f"Connected to {self.host}:{self.port}")
            threading.Thread(target=self.receive_messages).start()
            threading.Thread(target=self.send_messages).start()
        except Exception as e:
            print(f"Could not connect: {e}")

    def accept_connections(self):
        try:
            self.client_socket, addr = self.server_socket.accept()
            print(f"Client connected from {addr[0]}:{addr[1]}")
            threading.Thread(target=self.receive_messages).start()
            threading.Thread(target=self.send_messages).start()
        except Exception as e:
            print(f"Error accepting connection: {e}")
            self.stop()

    def receive_messages(self):
        while self.running:
            try:
                if self.is_server:
                    message = self.client_socket.recv(1024).decode('utf-8')
                else:
                    message = self.client_socket.recv(1024).decode('utf-8')

                if not message:
                    break

                print("Client: " + message)
            except Exception as e:
                print(f"Connection lost: {e}")
                self.stop()
                break

    def send_messages(self):
        while self.running:
            try:
                message = input()
                if message.lower() == 'exit':
                    self.stop()
                    break
                if self.is_server:
                    self.client_socket.send(message.encode('utf-8'))
                else:
                    self.client_socket.send(message.encode('utf-8'))
            except Exception as e:
                print(f"Error sending message: {e}")
                self.stop()
                break

    def stop(self):
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        if self.client_socket:
            self.client_socket.close()
        print("Exiting...")

def main():
    messenger = Messenger()

    while True:
        action = input("Create server (s), connect to server (c), or exit (e): ").lower()

        if action == 's':
            host = input("Enter host: ")
            port = input("Enter port: ")
            messenger.create_server(host, port)
            break
        elif action == 'c':
            host = input("Enter host: ")
            port = input("Enter port: ")
            messenger.connect_to_server(host, port)
            break
        elif action == 'e':
            messenger.stop()
            break
        else:
            print("Invalid action.")

if __name__ == "__main__":
    main()
