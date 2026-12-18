
def encrypt(text, key):
    key = ''.join(c.upper() for c in key if c.isalpha())
    if not key:
        raise ValueError("Vigenere key must contain letters.")

    result = []
    key_index = 0

    for char in text:
        if char.isalpha():
            shift = ord(key[key_index % len(key)]) - ord('A')
            base = ord('A') if char.isupper() else ord('a')
            result.append(chr((ord(char) - base + shift) % 26 + base))
            key_index += 1
        else:
            result.append(char)

    return ''.join(result)


def decrypt(text, key):
    key = ''.join(c.upper() for c in key if c.isalpha())
    if not key:
        raise ValueError("Vigenere key must contain letters.")

    result = []
    key_index = 0

    for char in text:
        if char.isalpha():
            shift = ord(key[key_index % len(key)]) - ord('A')
            base = ord('A') if char.isupper() else ord('a')
            result.append(chr((ord(char) - base - shift) % 26 + base))
            key_index += 1
        else:
            result.append(char)

    return ''.join(result)
