
import sys
import socket
import json
import base64
import threading

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel
)
from PyQt5.QtCore import QThread, pyqtSignal

from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP, AES


HOST = "127.0.0.1"
PORT = 12345


class ServerThread(QThread):
    status_signal = pyqtSignal(str)
    message_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.server_socket = None
        self.client_socket = None
        self.aes_key = None
        self.running = True
        self.send_lock = threading.Lock()

    def run(self):
        try:
            rsa_key = RSA.generate(2048)
            private_key = PKCS1_OAEP.new(rsa_key)
            public_key = rsa_key.publickey().export_key()

            self.server_socket = socket.socket(
                socket.AF_INET, socket.SOCK_STREAM
            )
            self.server_socket.setsockopt(
                socket.SOL_SOCKET, socket.SO_REUSEADDR, 1
            )
            self.server_socket.bind((HOST, PORT))
            self.server_socket.listen(1)

            self.status_signal.emit(
                f"Server đang chạy tại {HOST}:{PORT}"
            )
            self.status_signal.emit("Đang chờ Client kết nối...")

            self.client_socket, address = self.server_socket.accept()
            self.status_signal.emit(f"Client đã kết nối: {address}")

            self.client_socket.sendall(
                json.dumps({
                    "type": "public_key",
                    "key": public_key.decode()
                }).encode() + b"\n"
            )

            file = self.client_socket.makefile("r", encoding="utf-8")
            key_data = json.loads(file.readline())

            encrypted_key = base64.b64decode(key_data["key"])
            self.aes_key = private_key.decrypt(encrypted_key)

            self.status_signal.emit("Trao đổi khóa RSA thành công.")
            self.status_signal.emit("Kết nối AES đã sẵn sàng.")

            while self.running:
                line = file.readline()

                if not line:
                    break

                data = json.loads(line)

                if data.get("type") == "message":
                    nonce = base64.b64decode(data["nonce"])
                    tag = base64.b64decode(data["tag"])
                    ciphertext = base64.b64decode(data["ciphertext"])

                    cipher = AES.new(
                        self.aes_key, AES.MODE_EAX, nonce=nonce
                    )
                    message = cipher.decrypt_and_verify(
                        ciphertext, tag
                    ).decode("utf-8")

                    self.message_signal.emit("Client: " + message)

        except Exception as e:
            if self.running:
                self.status_signal.emit(f"Lỗi Server: {e}")

        finally:
            self.running = False
            if self.client_socket:
                self.client_socket.close()
            if self.server_socket:
                self.server_socket.close()
            self.status_signal.emit("Server đã dừng.")

    def send_text(self, message):
        if not self.client_socket or not self.aes_key:
            self.status_signal.emit("Chưa có Client kết nối.")
            return

        try:
            cipher = AES.new(self.aes_key, AES.MODE_EAX)
            ciphertext, tag = cipher.encrypt_and_digest(
                message.encode("utf-8")
            )

            data = {
                "type": "message",
                "nonce": base64.b64encode(cipher.nonce).decode(),
                "tag": base64.b64encode(tag).decode(),
                "ciphertext": base64.b64encode(ciphertext).decode()
            }

            with self.send_lock:
                self.client_socket.sendall(
                    json.dumps(data).encode() + b"\n"
                )

            self.message_signal.emit("Server: " + message)

        except Exception as e:
            self.status_signal.emit(f"Lỗi gửi tin: {e}")

    def stop(self):
        self.running = False

        if self.client_socket:
            try:
                self.client_socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            self.client_socket.close()

        if self.server_socket:
            self.server_socket.close()


class ServerWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("AES-RSA Socket Server")
        self.setGeometry(300, 150, 600, 450)

        self.worker = None

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        self.status_label = QLabel("Server chưa khởi động")
        layout.addWidget(self.status_label)

        self.chat_box = QTextEdit()
        self.chat_box.setReadOnly(True)
        layout.addWidget(self.chat_box)

        input_layout = QHBoxLayout()

        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Nhập tin nhắn...")
        input_layout.addWidget(self.message_input)

        self.send_button = QPushButton("Gửi")
        self.send_button.clicked.connect(self.send_message)
        input_layout.addWidget(self.send_button)

        layout.addLayout(input_layout)

        self.start_button = QPushButton("Khởi động Server")
        self.start_button.clicked.connect(self.start_server)
        layout.addWidget(self.start_button)

    def start_server(self):
        self.start_button.setEnabled(False)

        self.worker = ServerThread()
        self.worker.status_signal.connect(self.update_status)
        self.worker.message_signal.connect(self.show_message)
        self.worker.start()

    def update_status(self, text):
        self.status_label.setText(text)
        self.chat_box.append("[Thông báo] " + text)

    def show_message(self, text):
        self.chat_box.append(text)

    def send_message(self):
        message = self.message_input.text().strip()

        if message and self.worker:
            self.worker.send_text(message)
            self.message_input.clear()

    def closeEvent(self, event):
        if self.worker:
            self.worker.stop()
            self.worker.wait(1000)
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ServerWindow()
    window.show()
    sys.exit(app.exec_())
