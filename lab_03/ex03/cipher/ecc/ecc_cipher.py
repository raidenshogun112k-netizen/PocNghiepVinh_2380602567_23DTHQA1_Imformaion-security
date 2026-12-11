
import os
from ecdsa import SigningKey, VerifyingKey, NIST256p, BadSignatureError


class ECCipher:
    def __init__(self):
        self.key_folder = os.path.join(
            os.path.dirname(__file__), "keys"
        )
        os.makedirs(self.key_folder, exist_ok=True)

        self.private_key_path = os.path.join(
            self.key_folder, "privateKey.pem"
        )
        self.public_key_path = os.path.join(
            self.key_folder, "publicKey.pem"
        )

    def generate_keys(self):
        private_key = SigningKey.generate(curve=NIST256p)
        public_key = private_key.verifying_key

        with open(self.private_key_path, "wb") as f:
            f.write(private_key.to_pem())

        with open(self.public_key_path, "wb") as f:
            f.write(public_key.to_pem())

    def load_keys(self):
        with open(self.private_key_path, "rb") as f:
            private_key = SigningKey.from_pem(f.read())

        with open(self.public_key_path, "rb") as f:
            public_key = VerifyingKey.from_pem(f.read())

        return private_key, public_key

    def sign(self, message, private_key):
        signature = private_key.sign(message.encode("utf-8"))
        return signature

    def verify(self, message, signature, public_key):
        try:
            return public_key.verify(
                signature,
                message.encode("utf-8")
            )
        except BadSignatureError:
            return False
