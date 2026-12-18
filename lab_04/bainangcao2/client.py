
import sys
import socket
import json
import base64
import hashlib

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QLabel, QPushButton, QTextEdit
)
from PyQt5.QtCore import QThread, pyqtSignal

from cryptography.hazmat.primitives import serialization


HOST = "127.0.0.1"
PORT = 12346


class ClientThread(QThread):
    message = pyqtSignal(str)

    def run(self):
        try:
            self.message.emit("Dang ket noi den Server...")

            with socket.create_connection((HOST, PORT), timeout=30) as client:
                client.settimeout(60)

                self.message.emit("Da ket noi Server thanh cong!")

                file = client.makefile("rb")

                # Nhan khoa cong khai cua Server
                received = file.readline()

                if not received:
                    raise ConnectionError("Khong nhan duoc khoa tu Server.")

                server_data = json.loads(received.decode())

                server_pem = base64.b64decode(
                    server_data["public_key"]
                )

                server_public_key = serialization.load_pem_public_key(
                    server_pem
                )

                self.message.emit("Da nhan khoa cong khai cua Server.")

                # Tao khoa rieng va khoa cong khai cua Client
                parameters = server_public_key.parameters()
                private_key = parameters.generate_private_key()
                public_key = private_key.public_key()

                public_pem = public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                )

                # Gui khoa cong khai cua Client cho Server
                data = {
                    "public_key": base64.b64encode(
                        public_pem
                    ).decode()
                }

                client.sendall(json.dumps(data).encode() + b"\n")

                self.message.emit("Da gui khoa cong khai cua Client.")

                # Client tinh khoa bi mat chung
                shared_key = private_key.exchange(server_public_key)

                fingerprint = hashlib.sha256(shared_key).hexdigest()

                self.message.emit("Da tinh khoa bi mat chung!")
                self.message.emit(f"SHA-256: {fingerprint}")
                self.message.emit("Hoan tat trao doi khoa.")

                file.close()

        except Exception as e:
            self.message.emit(f"Loi: {e}")


class ClientWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Diffie-Hellman - Client")
        self.setGeometry(350, 250, 600, 400)

        widget = QWidget()
        self.setCentralWidget(widget)

        layout = QVBoxLayout()

        self.title = QLabel("DIFFIE-HELLMAN CLIENT")
        self.title.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )

        self.status = QTextEdit()
        self.status.setReadOnly(True)

        self.connect_button = QPushButton("Connect to Server")
        self.connect_button.clicked.connect(self.connect_server)

        layout.addWidget(self.title)
        layout.addWidget(self.status)
        layout.addWidget(self.connect_button)

        widget.setLayout(layout)

        self.client_thread = None

    def connect_server(self):
        self.connect_button.setEnabled(False)
        self.status.append("Dang khoi dong Client...")

        self.client_thread = ClientThread()
        self.client_thread.message.connect(self.status.append)
        self.client_thread.finished.connect(
            lambda: self.connect_button.setEnabled(True)
        )
        self.client_thread.start()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = ClientWindow()
    window.show()

    sys.exit(app.exec_())
