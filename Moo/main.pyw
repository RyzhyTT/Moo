import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, Entry, Button, Label, Toplevel, messagebox

class Messenger:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Moo")

        self.host = None
        self.port = None
        self.server_socket = None
        self.client_socket = None
        self.is_server = False

        self.chat_history = scrolledtext.ScrolledText(self.root, state=tk.DISABLED)
        self.chat_history.pack(padx=10, pady=10)

        self.message_entry = Entry(self.root)
        self.message_entry.pack(padx=10, pady=5)

        self.send_button = Button(self.root, text="Send", command=self.send_message)
        self.send_button.pack(pady=5)

        self.create_menu()

    def create_menu(self):
        menubar = tk.Menu(self.root)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Create Server", command=self.create_server_window)
        filemenu.add_command(label="Connect to Server", command=self.connect_to_server_window)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=filemenu)
        self.root.config(menu=menubar)

    def create_server_window(self):
        server_window = Toplevel(self.root)
        server_window.title("Create Server")
        server_window.geometry("255x157")

        host_label = Label(server_window, text="Host:")
        host_label.pack(padx=5, pady=5)
        host_entry = Entry(server_window)
        host_entry.insert(0, '127.0.0.1')
        host_entry.pack(padx=5, pady=5)

        port_label = Label(server_window, text="Port:")
        port_label.pack(padx=5, pady=5)
        port_entry = Entry(server_window)
        port_entry.insert(0, '12345')
        port_entry.pack(padx=5, pady=5)

        create_button = Button(server_window, text="Create", command=lambda: self.create_server(host_entry.get(), int(port_entry.get()), server_window))
        create_button.pack(pady=10)

    def connect_to_server_window(self):
        connect_window = Toplevel(self.root)
        connect_window.title("Connect to Server")
        connect_window.geometry("255x157")

        host_label = Label(connect_window, text="Host:")
        host_label.pack(padx=5, pady=5)
        host_entry = Entry(connect_window)
        host_entry.insert(0, '127.0.0.1')
        host_entry.pack(padx=5, pady=5)

        port_label = Label(connect_window, text="Port:")
        port_label.pack(padx=5, pady=5)
        port_entry = Entry(connect_window)
        port_entry.insert(0, '12345')
        port_entry.pack(padx=5, pady=5)

        connect_button = Button(connect_window, text="Connect", command=lambda: self.connect_to_server(host_entry.get(), int(port_entry.get()), connect_window))
        connect_button.pack(pady=10)

    def create_server(self, host, port, window):
        try:
            self.host = host
            self.port = int(port)
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(1)
            self.is_server = True
            self.update_chat_history(f"Server started on {self.host}:{self.port}")
            threading.Thread(target=self.accept_connections).start()
            window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Could not create server: {e}")

    def connect_to_server(self, host, port, window):
        try:
            self.host = host
            self.port = int(port)
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.update_chat_history(f"Connected to {self.host}:{self.port}")
            threading.Thread(target=self.receive_messages).start()
            window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Could not connect: {e}")

    def accept_connections(self):
        try:
            self.client_socket, addr = self.server_socket.accept()
            self.update_chat_history(f"Client connected from {addr[0]}:{addr[1]}")
            threading.Thread(target=self.receive_messages).start()
        except Exception as e:
            self.update_chat_history(f"Error accepting connection: {e}")

    def receive_messages(self):
        while True:
            try:
                if self.is_server:
                    message = self.client_socket.recv(1024).decode('utf-8')
                else:
                    message = self.client_socket.recv(1024).decode('utf-8')

                if not message:
                    break

                self.update_chat_history("Client: " + message)
            except Exception as e:
                self.update_chat_history(f"Connection lost: {e}")
                break

    def send_message(self):
        message = self.message_entry.get()
        if message:
            try:
                if self.is_server:
                    self.client_socket.send(message.encode('utf-8'))
                else:
                    self.client_socket.send(message.encode('utf-8'))

                self.update_chat_history("You: " + message)
                self.message_entry.delete(0, tk.END)
            except Exception as e:
                self.update_chat_history(f"Error sending message: {e}")

    def update_chat_history(self, message):
        self.chat_history.config(state=tk.NORMAL)
        self.chat_history.insert(tk.END, message + "\n")
        self.chat_history.config(state=tk.DISABLED)
        self.chat_history.yview(tk.END)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    messenger = Messenger()
    messenger.run()
