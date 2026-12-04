from .alphabet import ALPHABET


class CaesarCipher:
    def __init__(self):
        self.alphabet = ALPHABET

    def encrypt_text(self, text: str, key: int) -> str:
        encrypted_text = ""

        for char in text.upper():
            if char in self.alphabet:
                index = self.alphabet.index(char)
                new_index = (index + key) % len(self.alphabet)
                encrypted_text += self.alphabet[new_index]
            else:
                encrypted_text += char

        return encrypted_text

    def decrypt_text(self, text: str, key: int) -> str:
        decrypted_text = ""

        for char in text.upper():
            if char in self.alphabet:
                index = self.alphabet.index(char)
                new_index = (index - key) % len(self.alphabet)
                decrypted_text += self.alphabet[new_index]
            else:
                decrypted_text += char

        return decrypted_text