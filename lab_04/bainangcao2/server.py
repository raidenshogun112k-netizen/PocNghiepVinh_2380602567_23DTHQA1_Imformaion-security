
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

from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization


HOST = "127.0.0.1"
PORT = 12346


class ServerThread(QThread):
    message = pyqtSignal(str)

    def run(self):
        server = None

        try:
            self.message.emit("Dang tao tham so Diffie-Hellman...")

            # Tao tham so va khoa rieng cua Server
            parameters = dh.generate_parameters(
                generator=2,
                key_size=2048
            )

            private_key = parameters.generate_private_key()
            public_key = private_key.public_key()

            # Chuyen khoa cong khai sang PEM
            public_pem = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )

            self.message.emit("Da tao cap khoa cua Server.")

            # Khoi tao TCP Server
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind((HOST, PORT))
            server.listen(1)

            self.message.emit(
                f"Server dang cho Client ket noi tai {HOST}:{PORT}"
            )

            conn, address = server.accept()

            with conn:
                self.message.emit(f"Client da ket noi: {address}")

                # Gui khoa cong khai cua Server cho Client
                data = {
                    "public_key": base64.b64encode(public_pem).decode()
                }

                conn.sendall(json.dumps(data).encode() + b"\n")

                # Nhan khoa cong khai cua Client
                file = conn.makefile("rb")
                received = file.readline()

                if not received:
                    raise ConnectionError("Client da dong ket noi.")

                client_data = json.loads(received.decode())

                client_pem = base64.b64decode(
                    client_data["public_key"]
                )

                client_public_key = serialization.load_pem_public_key(
                    client_pem
                )

                # Server tinh khoa bi mat chung
                shared_key = private_key.exchange(client_public_key)

                # Hien thi ma bam SHA-256 cua khoa chung
                fingerprint = hashlib.sha256(shared_key).hexdigest()

                self.message.emit("Da nhan khoa cong khai tu Client.")
                self.message.emit("Da tinh khoa bi mat chung!")
                self.message.emit(f"SHA-256: {fingerprint}")
                self.message.emit("Hoan tat trao doi khoa.")

        except Exception as e:
            self.message.emit(f"Loi: {e}")

        finally:
            if server:
                server.close()


class ServerWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Diffie-Hellman - Server")
        self.setGeometry(300, 200, 600, 400)

        widget = QWidget()
        self.setCentralWidget(widget)

        layout = QVBoxLayout()

        self.title = QLabel("DIFFIE-HELLMAN SERVER")
        self.title.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )

        self.status = QTextEdit()
        self.status.setReadOnly(True)

        self.start_button = QPushButton("Start Server")
        self.start_button.clicked.connect(self.start_server)

        layout.addWidget(self.title)
        layout.addWidget(self.status)
        layout.addWidget(self.start_button)

        widget.setLayout(layout)

        self.server_thread = None

    def start_server(self):
        self.start_button.setEnabled(False)
        self.status.append("Dang khoi dong Server...")

        self.server_thread = ServerThread()
        self.server_thread.message.connect(self.status.append)
        self.server_thread.finished.connect(
            lambda: self.start_button.setEnabled(True)
        )
        self.server_thread.start()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = ServerWindow()
    window.show()

    sys.exit(app.exec_())
