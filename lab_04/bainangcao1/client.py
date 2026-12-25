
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
from Crypto.Random import get_random_bytes


HOST = "127.0.0.1"
PORT = 12345


class ClientThread(QThread):
    status_signal = pyqtSignal(str)
    message_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.client_socket = None
        self.aes_key = None
        self.running = True
        self.send_lock = threading.Lock()

    def run(self):
        try:
            self.client_socket = socket.socket(
                socket.AF_INET, socket.SOCK_STREAM
            )

            self.client_socket.connect((HOST, PORT))
            self.status_signal.emit("Đã kết nối Server.")

            file = self.client_socket.makefile(
                "r", encoding="utf-8"
            )

            # Nhận khóa RSA công khai từ Server
            public_data = json.loads(file.readline())

            if public_data.get("type") != "public_key":
                raise Exception("Không nhận được khóa RSA.")

            public_key = RSA.import_key(
                public_data["key"].encode()
            )

            # Tạo khóa AES ngẫu nhiên
            self.aes_key = get_random_bytes(32)

            # Mã hóa khóa AES bằng RSA
            rsa_cipher = PKCS1_OAEP.new(public_key)
            encrypted_key = rsa_cipher.encrypt(self.aes_key)

            key_data = {
                "type": "aes_key",
                "key": base64.b64encode(
                    encrypted_key
                ).decode()
            }

            self.client_socket.sendall(
                json.dumps(key_data).encode() + b"\n"
            )

            self.status_signal.emit(
                "Đã trao đổi khóa RSA và AES thành công."
            )

            # Nhận tin nhắn từ Server
            while self.running:
                line = file.readline()

                if not line:
                    break

                data = json.loads(line)

                if data.get("type") == "message":
                    nonce = base64.b64decode(data["nonce"])
                    tag = base64.b64decode(data["tag"])
                    ciphertext = base64.b64decode(
                        data["ciphertext"]
                    )

                    cipher = AES.new(
                        self.aes_key,
                        AES.MODE_EAX,
                        nonce=nonce
                    )

                    message = cipher.decrypt_and_verify(
                        ciphertext, tag
                    ).decode("utf-8")

                    self.message_signal.emit(
                        "Server: " + message
                    )

        except Exception as e:
            if self.running:
                self.status_signal.emit(
                    f"Lỗi Client: {e}"
                )

        finally:
            self.running = False

            if self.client_socket:
                self.client_socket.close()

            self.status_signal.emit(
                "Client đã ngắt kết nối."
            )

    def send_text(self, message):
        if not self.client_socket or not self.aes_key:
            self.status_signal.emit(
                "Chưa kết nối được với Server."
            )
            return

        try:
            cipher = AES.new(
                self.aes_key, AES.MODE_EAX
            )

            ciphertext, tag = cipher.encrypt_and_digest(
                message.encode("utf-8")
            )

            data = {
                "type": "message",
                "nonce": base64.b64encode(
                    cipher.nonce
                ).decode(),
                "tag": base64.b64encode(tag).decode(),
                "ciphertext": base64.b64encode(
                    ciphertext
                ).decode()
            }

            with self.send_lock:
                self.client_socket.sendall(
                    json.dumps(data).encode() + b"\n"
                )

            self.message_signal.emit(
                "Client: " + message
            )

        except Exception as e:
            self.status_signal.emit(
                f"Lỗi gửi tin nhắn: {e}"
            )

    def stop(self):
        self.running = False

        if self.client_socket:
            try:
                self.client_socket.shutdown(
                    socket.SHUT_RDWR
                )
            except OSError:
                pass

            self.client_socket.close()


class ClientWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("AES-RSA Socket Client")
        self.setGeometry(350, 180, 600, 450)

        self.worker = None

        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)

        self.status_label = QLabel(
            "Client chưa kết nối"
        )
        layout.addWidget(self.status_label)

        self.chat_box = QTextEdit()
        self.chat_box.setReadOnly(True)
        layout.addWidget(self.chat_box)

        input_layout = QHBoxLayout()

        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText(
            "Nhập tin nhắn..."
        )
        input_layout.addWidget(self.message_input)

        self.send_button = QPushButton("Gửi")
        self.send_button.clicked.connect(
            self.send_message
        )
        input_layout.addWidget(self.send_button)

        layout.addLayout(input_layout)

        self.connect_button = QPushButton(
            "Kết nối Server"
        )
        self.connect_button.clicked.connect(
            self.connect_server
        )
        layout.addWidget(self.connect_button)

    def connect_server(self):
        self.connect_button.setEnabled(False)

        self.worker = ClientThread()
        self.worker.status_signal.connect(
            self.update_status
        )
        self.worker.message_signal.connect(
            self.show_message
        )
        self.worker.start()

    def update_status(self, text):
        self.status_label.setText(text)
        self.chat_box.append(
            "[Thông báo] " + text
        )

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

    window = ClientWindow()
    window.show()

    sys.exit(app.exec_())
