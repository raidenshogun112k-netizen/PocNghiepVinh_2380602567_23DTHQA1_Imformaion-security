
import sys
import ssl
import socket
import threading
import queue
import base64
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image


ROOT_DIR = Path(__file__).resolve().parent.parent
APP_DIR = Path(__file__).resolve().parent

SSL_DIR = ROOT_DIR / "ssl"
CERT_FILE = SSL_DIR / "certificates" / "server-cert.crt"
KEY_FILE = SSL_DIR / "certificates" / "server-key.key"

BLOCKCHAIN_DIR = ROOT_DIR / "blockchain"
sys.path.insert(0, str(BLOCKCHAIN_DIR))

from blockchain import Blockchain


class SecurityApplication:

    def __init__(self, root):
        self.root = root
        self.root.title("Information Security - Lab 5")
        self.root.geometry("760x520")
        self.root.resizable(False, False)
        self.center_window()

        self.blockchain = Blockchain()
        self.mining = False

        self.server_socket = None
        self.server_running = False
        self.server_clients = []
        self.server_lock = threading.Lock()

        self.client_socket = None
        self.client_running = False
        self.client_lock = threading.Lock()

        self.ssl_queue = queue.Queue()
        self.closing = False

        self.selected_image = None

        self.create_interface()

        self.root.after(100, self.process_ssl_messages)
        self.root.protocol("WM_DELETE_WINDOW", self.close_application)

    def center_window(self):
        self.root.update_idletasks()

        width = 760
        height = 520

        x = (self.root.winfo_screenwidth() - width) // 2
        y = (self.root.winfo_screenheight() - height) // 2

        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def create_interface(self):
        header = tk.Frame(
            self.root,
            bg="#172554",
            height=85
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="INFORMATION SECURITY",
            font=("Arial", 19, "bold"),
            bg="#172554",
            fg="white"
        ).pack(pady=(13, 3))

        tk.Label(
            header,
            text="LAB 5 - SECURITY APPLICATIONS",
            font=("Arial", 10),
            bg="#172554",
            fg="#bfdbfe"
        ).pack()

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TNotebook",
            background="#f1f5f9",
            borderwidth=0
        )
        style.configure(
            "TNotebook.Tab",
            font=("Arial", 10, "bold"),
            padding=(15, 8)
        )

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        self.tab_base64 = tk.Frame(self.tabs, bg="white")
        self.tab_ssl = tk.Frame(self.tabs, bg="white")
        self.tab_blockchain = tk.Frame(self.tabs, bg="white")
        self.tab_stego = tk.Frame(self.tabs, bg="white")

        self.tabs.add(self.tab_base64, text="Base64")
        self.tabs.add(self.tab_ssl, text="SSL")
        self.tabs.add(self.tab_blockchain, text="Blockchain")
        self.tabs.add(self.tab_stego, text="Steganography")

        self.create_base64_tab()
        self.create_ssl_tab()
        self.create_blockchain_tab()
        self.create_stego_tab()

    def page_title(self, parent, title, description):
        tk.Label(
            parent,
            text=title,
            font=("Arial", 16, "bold"),
            bg="white",
            fg="#172554"
        ).pack(pady=(10, 2))

        tk.Label(
            parent,
            text=description,
            font=("Arial", 9),
            bg="white",
            fg="#64748b"
        ).pack(pady=(0, 8))

    def create_textbox(self, parent, height=5):
        return tk.Text(
            parent,
            height=height,
            font=("Arial", 10),
            wrap="word",
            relief="solid",
            bd=1
        )

    def make_button(self, parent, text, command, color="#2563eb"):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            font=("Arial", 9, "bold"),
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=6
        )

    def create_base64_tab(self):
        page = self.tab_base64

        self.page_title(
            page,
            "BASE64 ENCODING / DECODING",
            "Ma hoa va giai ma van ban bang Base64"
        )

        tk.Label(
            page,
            text="Noi dung dau vao:",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=25)

        self.base64_input = self.create_textbox(page, 6)
        self.base64_input.pack(
            fill="x",
            padx=25,
            pady=5
        )

        buttons = tk.Frame(page, bg="white")
        buttons.pack(pady=6)

        self.make_button(
            buttons,
            "ENCODE",
            self.base64_encode,
            "#16a34a"
        ).pack(side="left", padx=8)

        self.make_button(
            buttons,
            "DECODE",
            self.base64_decode
        ).pack(side="left", padx=8)

        tk.Label(
            page,
            text="Ket qua:",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=25)

        self.base64_output = self.create_textbox(page, 6)
        self.base64_output.pack(
            fill="x",
            padx=25,
            pady=5
        )

    def base64_encode(self):
        message = self.base64_input.get("1.0", "end-1c")

        if not message:
            messagebox.showwarning(
                "Thong bao",
                "Vui long nhap noi dung!"
            )
            return

        result = base64.b64encode(
            message.encode("utf-8")
        ).decode("utf-8")

        self.base64_output.delete("1.0", "end")
        self.base64_output.insert("1.0", result)

    def base64_decode(self):
        message = self.base64_input.get(
            "1.0",
            "end-1c"
        ).strip()

        try:
            result = base64.b64decode(
                message,
                validate=True
            ).decode("utf-8")

            self.base64_output.delete("1.0", "end")
            self.base64_output.insert("1.0", result)

        except Exception:
            messagebox.showerror(
                "Loi",
                "Chuoi Base64 khong hop le!"
            )

    def create_ssl_tab(self):
        page = self.tab_ssl

        self.page_title(
            page,
            "SSL COMMUNICATION",
            "Giao tiep an toan giua Client va Server"
        )

        self.ssl_status = tk.Label(
            page,
            text="Server: Chua khoi dong | Client: Chua ket noi",
            bg="white",
            fg="#dc2626",
            font=("Arial", 9, "bold")
        )
        self.ssl_status.pack(pady=3)

        buttons = tk.Frame(page, bg="white")
        buttons.pack(pady=5)

        self.make_button(
            buttons,
            "START SERVER",
            self.start_ssl_server,
            "#16a34a"
        ).pack(side="left", padx=4)

        self.make_button(
            buttons,
            "STOP SERVER",
            self.stop_ssl_server,
            "#dc2626"
        ).pack(side="left", padx=4)

        self.make_button(
            buttons,
            "CONNECT CLIENT",
            self.connect_ssl_client
        ).pack(side="left", padx=4)

        tk.Label(
            page,
            text="Lich su giao tiep:",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(5, 2))

        self.ssl_log = self.create_textbox(page, 10)
        self.ssl_log.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=4
        )

        send_frame = tk.Frame(page, bg="white")
        send_frame.pack(
            fill="x",
            padx=20,
            pady=6
        )

        self.ssl_message = tk.Entry(
            send_frame,
            font=("Arial", 10)
        )
        self.ssl_message.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=6,
            padx=(0, 8)
        )

        self.ssl_message.bind(
            "<Return>",
            lambda event: self.send_ssl_message()
        )

        self.make_button(
            send_frame,
            "SEND",
            self.send_ssl_message
        ).pack(side="right")

    def ssl_log_message(self, message):
        self.ssl_queue.put(message)

    def process_ssl_messages(self):
        if self.closing:
            return

        try:
            while True:
                message = self.ssl_queue.get_nowait()

                self.ssl_log.insert(
                    "end",
                    message + "\n"
                )
                self.ssl_log.see("end")

        except queue.Empty:
            pass

        if self.server_running and self.client_running:
            self.ssl_status.config(
                text="Server: Dang chay | Client: Da ket noi",
                fg="#16a34a"
            )
        elif self.server_running:
            self.ssl_status.config(
                text="Server: Dang chay | Client: Chua ket noi",
                fg="#d97706"
            )
        else:
            self.ssl_status.config(
                text="Server: Chua khoi dong | Client: Chua ket noi",
                fg="#dc2626"
            )

        self.root.after(100, self.process_ssl_messages)

    def start_ssl_server(self):
        if self.server_running:
            messagebox.showinfo(
                "Thong bao",
                "Server dang chay!"
            )
            return

        if not CERT_FILE.exists() or not KEY_FILE.exists():
            messagebox.showerror(
                "Loi",
                "Khong tim thay chung chi SSL!\n"
                f"{CERT_FILE}\n{KEY_FILE}"
            )
            return

        self.server_running = True

        threading.Thread(
            target=self.ssl_server_thread,
            daemon=True
        ).start()

    def ssl_server_thread(self):
        server = None

        try:
            context = ssl.SSLContext(
                ssl.PROTOCOL_TLS_SERVER
            )

            context.load_cert_chain(
                certfile=str(CERT_FILE),
                keyfile=str(KEY_FILE)
            )

            server = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            server.setsockopt(
                socket.SOL_SOCKET,
                socket.SO_REUSEADDR,
                1
            )

            server.bind(("localhost", 12345))
            server.listen(5)
            server.settimeout(1)

            self.server_socket = server

            self.ssl_log_message(
                "[SERVER] Dang cho Client ket noi."
            )

            while self.server_running:
                try:
                    raw_socket, address = server.accept()

                    if not self.server_running:
                        raw_socket.close()
                        break

                    client = context.wrap_socket(
                        raw_socket,
                        server_side=True
                    )

                    client.settimeout(1)

                    with self.server_lock:
                        self.server_clients.append(client)

                    self.ssl_log_message(
                        f"[SERVER] Client da ket noi: {address}"
                    )

                    threading.Thread(
                        target=self.ssl_handle_client,
                        args=(client,),
                        daemon=True
                    ).start()

                except socket.timeout:
                    continue

                except OSError as error:
                    if self.server_running:
                        self.ssl_log_message(
                            f"[SERVER ERROR] {error}"
                        )
                    break

        except Exception as error:
            self.ssl_log_message(
                f"[SERVER ERROR] {error}"
            )

        finally:
            self.server_running = False

            if server:
                try:
                    server.close()
                except OSError:
                    pass

            self.server_socket = None

            self.ssl_log_message(
                "[SERVER] Da dung."
            )

    def ssl_handle_client(self, client):
        try:
            while self.server_running:
                try:
                    data = client.recv(4096)

                    if not data:
                        break

                    message = data.decode(
                        "utf-8",
                        errors="replace"
                    )

                    self.ssl_log_message(
                        "[SERVER NHAN] " + message
                    )

                    response = "SERVER DA NHAN: " + message

                    client.sendall(
                        response.encode("utf-8")
                    )

                    self.ssl_log_message(
                        "[SERVER GUI] " + response
                    )

                except socket.timeout:
                    continue

        except OSError as error:
            if self.server_running:
                self.ssl_log_message(
                    f"[SERVER CLIENT ERROR] {error}"
                )

        except Exception as error:
            self.ssl_log_message(
                f"[SERVER CLIENT ERROR] {error}"
            )

        finally:
            with self.server_lock:
                if client in self.server_clients:
                    self.server_clients.remove(client)

            try:
                client.close()
            except OSError:
                pass

            self.ssl_log_message(
                "[SERVER] Client da ngat ket noi."
            )

    def connect_ssl_client(self):
        if not self.server_running:
            messagebox.showwarning(
                "Thong bao",
                "Hay START SERVER truoc!"
            )
            return

        if self.client_running:
            messagebox.showinfo(
                "Thong bao",
                "Client da ket noi!"
            )
            return

        threading.Thread(
            target=self.ssl_client_thread,
            daemon=True
        ).start()

    def ssl_client_thread(self):
        client = None

        try:
            context = ssl.SSLContext(
                ssl.PROTOCOL_TLS_CLIENT
            )

            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE

            raw_socket = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            raw_socket.settimeout(5)

            client = context.wrap_socket(
                raw_socket,
                server_hostname="localhost"
            )

            client.connect(("localhost", 12345))
            client.settimeout(1)

            with self.client_lock:
                self.client_socket = client
                self.client_running = True

            self.ssl_log_message(
                "[CLIENT] Da ket noi SSL thanh cong."
            )

            while self.client_running:
                try:
                    data = client.recv(4096)

                    if not data:
                        break

                    message = data.decode(
                        "utf-8",
                        errors="replace"
                    )

                    self.ssl_log_message(
                        "[CLIENT NHAN] " + message
                    )

                except socket.timeout:
                    continue

        except Exception as error:
            self.ssl_log_message(
                f"[CLIENT ERROR] {error}"
            )

        finally:
            self.client_running = False

            with self.client_lock:
                if self.client_socket is client:
                    self.client_socket = None

            if client:
                try:
                    client.close()
                except OSError:
                    pass

            self.ssl_log_message(
                "[CLIENT] Da dong ket noi."
            )

    def send_ssl_message(self):
        message = self.ssl_message.get().strip()

        if not message:
            return

        with self.client_lock:
            client = self.client_socket

        if not self.client_running or not client:
            messagebox.showwarning(
                "Thong bao",
                "Hay khoi dong Server va ket noi Client truoc!"
            )
            return

        try:
            client.sendall(
                message.encode("utf-8")
            )

            self.ssl_log_message(
                "[CLIENT GUI] " + message
            )

            self.ssl_message.delete(0, "end")

        except OSError as error:
            self.ssl_log_message(
                f"[CLIENT GUI ERROR] {error}"
            )

            messagebox.showerror(
                "SSL Error",
                str(error)
            )

    def stop_ssl_server(self):
        self.server_running = False
        self.client_running = False

        with self.client_lock:
            client = self.client_socket
            self.client_socket = None

        if client:
            try:
                client.close()
            except OSError:
                pass

        with self.server_lock:
            clients = list(self.server_clients)
            self.server_clients.clear()

        for client in clients:
            try:
                client.close()
            except OSError:
                pass

        server = self.server_socket

        if server:
            try:
                server.close()
            except OSError:
                pass

        self.ssl_log_message(
            "[SSL] Dang dung cac ket noi."
        )

    def create_blockchain_tab(self):
        page = self.tab_blockchain

        self.page_title(
            page,
            "BLOCKCHAIN",
            "Tao giao dich, khai thac khoi va kiem tra chuoi"
        )

        form = tk.Frame(page, bg="white")
        form.pack(
            fill="x",
            padx=25,
            pady=3
        )

        tk.Label(
            form,
            text="Nguoi gui:",
            bg="white",
            font=("Arial", 9)
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=4
        )

        self.sender_entry = tk.Entry(
            form,
            font=("Arial", 10)
        )
        self.sender_entry.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=10
        )

        tk.Label(
            form,
            text="Nguoi nhan:",
            bg="white",
            font=("Arial", 9)
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=4
        )

        self.receiver_entry = tk.Entry(
            form,
            font=("Arial", 10)
        )
        self.receiver_entry.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=10
        )

        tk.Label(
            form,
            text="So tien:",
            bg="white",
            font=("Arial", 9)
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=4
        )

        self.amount_entry = tk.Entry(
            form,
            font=("Arial", 10)
        )
        self.amount_entry.grid(
            row=2,
            column=1,
            sticky="ew",
            padx=10
        )

        form.columnconfigure(1, weight=1)

        buttons = tk.Frame(page, bg="white")
        buttons.pack(pady=6)

        self.add_transaction_button = self.make_button(
            buttons,
            "ADD TRANSACTION",
            self.add_blockchain_transaction
        )
        self.add_transaction_button.pack(
            side="left",
            padx=4
        )

        self.mine_button = self.make_button(
            buttons,
            "MINE BLOCK",
            self.mine_blockchain,
            "#16a34a"
        )
        self.mine_button.pack(
            side="left",
            padx=4
        )

        self.make_button(
            buttons,
            "CHECK BLOCKCHAIN",
            self.check_blockchain,
            "#9333ea"
        ).pack(
            side="left",
            padx=4
        )

        tk.Label(
            page,
            text="Thong tin Blockchain:",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(5, 2)
        )

        self.blockchain_output = self.create_textbox(
            page,
            10
        )
        self.blockchain_output.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=4
        )

        self.refresh_blockchain()

    def add_blockchain_transaction(self):
        if self.mining:
            messagebox.showwarning(
                "Thong bao",
                "Dang khai thac khoi, vui long cho!"
            )
            return

        sender = self.sender_entry.get().strip()
        receiver = self.receiver_entry.get().strip()
        amount = self.amount_entry.get().strip()

        if not sender or not receiver or not amount:
            messagebox.showwarning(
                "Thong bao",
                "Vui long nhap day du thong tin!"
            )
            return

        try:
            amount = float(amount)

            if amount <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Loi",
                "So tien phai lon hon 0!"
            )
            return

        block_number = self.blockchain.add_transaction(
            sender,
            receiver,
            amount
        )

        messagebox.showinfo(
            "Blockchain",
            f"Giao dich duoc them vao khoi #{block_number}"
        )

        self.refresh_blockchain()

    def mine_blockchain(self):
        if self.mining:
            messagebox.showinfo(
                "Thong bao",
                "Dang khai thac khoi!"
            )
            return

        if not self.blockchain.current_transactions:
            messagebox.showwarning(
                "Thong bao",
                "Hay them giao dich truoc khi khai thac!"
            )
            return

        self.mining = True
        self.mine_button.config(
            state="disabled",
            text="MINING..."
        )
        self.add_transaction_button.config(
            state="disabled"
        )

        self.blockchain_output.insert(
            "end",
            "\nDang khai thac khoi, vui long cho...\n"
        )
        self.blockchain_output.see("end")

        threading.Thread(
            target=self.mine_blockchain_thread,
            daemon=True
        ).start()

    def mine_blockchain_thread(self):
        try:
            previous_block = self.blockchain.get_previous_block()

            proof = self.blockchain.proof_of_work(
                previous_block.proof
            )

            previous_hash = previous_block.hash

            new_block = self.blockchain.create_block(
                proof,
                previous_hash
            )

            self.root.after(
                0,
                lambda: self.finish_mining(new_block)
            )

        except Exception as error:
            self.root.after(
                0,
                lambda: self.mining_error(error)
            )

    def finish_mining(self, block):
        self.mining = False

        self.mine_button.config(
            state="normal",
            text="MINE BLOCK"
        )
        self.add_transaction_button.config(
            state="normal"
        )

        self.refresh_blockchain()

        messagebox.showinfo(
            "Blockchain",
            f"Da tao thanh cong Block #{block.index}!"
        )

    def mining_error(self, error):
        self.mining = False

        self.mine_button.config(
            state="normal",
            text="MINE BLOCK"
        )
        self.add_transaction_button.config(
            state="normal"
        )

        messagebox.showerror(
            "Blockchain Error",
            str(error)
        )

    def check_blockchain(self):
        try:
            valid = self.blockchain.is_chain_valid(
                self.blockchain.chain
            )

            if valid:
                messagebox.showinfo(
                    "Blockchain",
                    "Blockchain hop le!"
                )
            else:
                messagebox.showerror(
                    "Blockchain",
                    "Blockchain khong hop le!"
                )

            self.refresh_blockchain()

        except Exception as error:
            messagebox.showerror(
                "Blockchain Error",
                str(error)
            )

    def refresh_blockchain(self):
        if not hasattr(self, "blockchain_output"):
            return

        self.blockchain_output.delete(
            "1.0",
            "end"
        )

        for block in self.blockchain.chain:
            info = (
                f"\n========== BLOCK #{block.index} ==========\n"
                f"Previous Hash: {block.previous_hash}\n"
                f"Timestamp: {block.timestamp}\n"
                f"Proof: {block.proof}\n"
                f"Transactions: {block.transactions}\n"
                f"Hash: {block.hash}\n"
            )

            self.blockchain_output.insert(
                "end",
                info
            )

        if self.blockchain.current_transactions:
            self.blockchain_output.insert(
                "end",
                "\nGiao dich dang cho:\n"
            )

            for transaction in self.blockchain.current_transactions:
                self.blockchain_output.insert(
                    "end",
                    str(transaction) + "\n"
                )

    def create_stego_tab(self):
        page = self.tab_stego

        self.page_title(
            page,
            "STEGANOGRAPHY",
            "Giau va giai ma thong diep trong hinh anh"
        )

        self.make_button(
            page,
            "CHON ANH GOC",
            self.select_image
        ).pack(pady=3)

        self.image_label = tk.Label(
            page,
            text="Chua chon anh",
            bg="white",
            fg="#64748b",
            font=("Arial", 9)
        )
        self.image_label.pack(pady=2)

        tk.Label(
            page,
            text="Thong diep can giau:",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(4, 2)
        )

        self.stego_message = self.create_textbox(
            page,
            2
        )
        self.stego_message.pack(
            fill="x",
            padx=25,
            pady=3
        )

        self.make_button(
            page,
            "ENCODE - GIAU THONG DIEP",
            self.encode_steganography,
            "#16a34a"
        ).pack(pady=4)

        self.make_button(
            page,
            "CHON ANH DA MA HOA DE GIAI MA",
            self.decode_steganography,
            "#9333ea"
        ).pack(pady=4)

        tk.Label(
            page,
            text="Ket qua giai ma:",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(
            anchor="w",
            padx=25,
            pady=(4, 2)
        )

        self.stego_output = self.create_textbox(
            page,
            3
        )
        self.stego_output.pack(
            fill="x",
            padx=25,
            pady=3
        )

    def select_image(self):
        path = filedialog.askopenfilename(
            title="Chon anh goc",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp"),
                ("All files", "*.*")
            ]
        )

        if path:
            self.selected_image = path

            self.image_label.config(
                text=Path(path).name
            )

    def encode_steganography(self):
        if not self.selected_image:
            messagebox.showwarning(
                "Thong bao",
                "Hay chon anh goc truoc!"
            )
            return

        message = self.stego_message.get(
            "1.0",
            "end-1c"
        )

        if not message:
            messagebox.showwarning(
                "Thong bao",
                "Hay nhap thong diep can giau!"
            )
            return

        try:
            message_bytes = message.encode("ascii")

            image = Image.open(
                self.selected_image
            ).convert("RGB")

            width, height = image.size

            binary_message = "".join(
                format(byte, "08b")
                for byte in message_bytes
            )

            binary_message += "1111111111111110"

            if len(binary_message) > width * height * 3:
                messagebox.showerror(
                    "Loi",
                    "Thong diep qua dai so voi kich thuoc anh!"
                )
                return

            pixels = list(image.getdata())
            bit_index = 0
            new_pixels = []

            for pixel in pixels:
                new_pixel = list(pixel)

                for channel in range(3):
                    if bit_index < len(binary_message):
                        new_pixel[channel] = (
                            new_pixel[channel] & 254
                        ) | int(binary_message[bit_index])

                        bit_index += 1

                new_pixels.append(tuple(new_pixel))

            encoded_image = Image.new(
                "RGB",
                (width, height)
            )

            encoded_image.putdata(new_pixels)

            output_file = APP_DIR / "encoded_image.png"

            encoded_image.save(output_file, format="PNG")

            self.stego_output.delete(
                "1.0",
                "end"
            )

            self.stego_output.insert(
                "1.0",
                f"Da tao anh thanh cong:\n{output_file}"
            )

            messagebox.showinfo(
                "Steganography",
                "Da giau thong diep thanh cong!\n\n"
                f"File: {output_file}"
            )

        except UnicodeEncodeError:
            messagebox.showerror(
                "Loi",
                "Hay dung ky tu tieng Anh khong dau "
                "de phu hop voi bai encrypt.py hien tai!"
            )

        except Exception as error:
            messagebox.showerror(
                "Steganography Error",
                str(error)
            )

    def decode_steganography(self):
        path = filedialog.askopenfilename(
            title="Chon anh da giau thong diep",
            filetypes=[
                ("PNG files", "*.png"),
                ("Image files", "*.png *.jpg *.jpeg *.bmp"),
                ("All files", "*.*")
            ]
        )

        if not path:
            return

        try:
            image = Image.open(path).convert("RGB")

            binary_message = ""

            for pixel in image.getdata():
                for channel in range(3):
                    binary_message += str(
                        pixel[channel] & 1
                    )

            end_marker = "1111111111111110"
            end_index = binary_message.find(end_marker)

            self.stego_output.delete(
                "1.0",
                "end"
            )

            if end_index == -1:
                self.stego_output.insert(
                    "1.0",
                    "Khong tim thay thong diep trong anh."
                )
                return

            binary_message = binary_message[:end_index]

            message_bytes = bytearray()

            for index in range(0, len(binary_message), 8):
                byte = binary_message[index:index + 8]

                if len(byte) == 8:
                    message_bytes.append(
                        int(byte, 2)
                    )

            message = message_bytes.decode("ascii")

            self.stego_output.insert(
                "1.0",
                message
            )

            messagebox.showinfo(
                "Steganography",
                "Giai ma thong diep thanh cong!"
            )

        except Exception as error:
            messagebox.showerror(
                "Steganography Error",
                str(error)
            )

    def close_application(self):
        self.closing = True
        self.stop_ssl_server()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = SecurityApplication(root)
    root.mainloop()
