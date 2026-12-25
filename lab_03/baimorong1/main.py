
import sys

from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QTabWidget,
    QMessageBox
)

from cipher import vigenere
from cipher import rail_fence
from cipher import playfair
from cipher import transposition


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Cryptography Demo")
        self.resize(800, 600)

        tabs = QTabWidget()

        tabs.addTab(
            self.create_tab("Vigenere", vigenere),
            "Vigenere"
        )

        tabs.addTab(
            self.create_tab("Rail Fence", rail_fence),
            "Rail Fence"
        )

        tabs.addTab(
            self.create_tab("Playfair", playfair),
            "Playfair"
        )

        tabs.addTab(
            self.create_tab("Transposition", transposition),
            "Transposition"
        )

        self.setCentralWidget(tabs)

    def create_tab(self, name, cipher_module):
        page = QWidget()
        layout = QVBoxLayout()

        title = QLabel(name + " Cipher")
        title.setStyleSheet(
            "font-size: 22px; font-weight: bold;"
        )
        layout.addWidget(title)

        layout.addWidget(QLabel("Plain Text / Cipher Text:"))

        input_text = QTextEdit()
        input_text.setPlaceholderText("Enter your text here...")
        layout.addWidget(input_text)

        if name == "Rail Fence":
            key_label = "Number of Rails:"
        elif name == "Transposition":
            key_label = "Number of Columns:"
        else:
            key_label = "Key:"

        layout.addWidget(QLabel(key_label))

        key_input = QLineEdit()
        key_input.setPlaceholderText("Enter key...")
        layout.addWidget(key_input)

        button_layout = QHBoxLayout()

        encrypt_button = QPushButton("Encrypt")
        decrypt_button = QPushButton("Decrypt")

        button_layout.addWidget(encrypt_button)
        button_layout.addWidget(decrypt_button)

        layout.addLayout(button_layout)

        layout.addWidget(QLabel("Result:"))

        output_text = QTextEdit()
        output_text.setReadOnly(True)
        layout.addWidget(output_text)

        def encrypt_text():
            try:
                text = input_text.toPlainText()
                key = key_input.text()

                if not text:
                    raise ValueError("Please enter text.")

                if not key:
                    raise ValueError("Please enter a key.")

                result = cipher_module.encrypt(text, key)
                output_text.setPlainText(result)

            except Exception as error:
                QMessageBox.warning(
                    page,
                    "Encryption Error",
                    str(error)
                )

        def decrypt_text():
            try:
                text = input_text.toPlainText()
                key = key_input.text()

                if not text:
                    raise ValueError("Please enter ciphertext.")

                if not key:
                    raise ValueError("Please enter a key.")

                result = cipher_module.decrypt(text, key)
                output_text.setPlainText(result)

            except Exception as error:
                QMessageBox.warning(
                    page,
                    "Decryption Error",
                    str(error)
                )

        encrypt_button.clicked.connect(encrypt_text)
        decrypt_button.clicked.connect(decrypt_text)

        page.setLayout(layout)
        return page


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())
