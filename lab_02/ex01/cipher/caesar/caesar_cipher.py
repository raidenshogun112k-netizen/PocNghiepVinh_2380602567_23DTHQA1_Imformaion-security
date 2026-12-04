
from cipher.caesar.alphabet import LETTERS


def encrypt(message, key):
    result = ""

    for character in message:
        if character.upper() in LETTERS:
            is_lower = character.islower()
            index = LETTERS.find(character.upper())
            new_index = (index + key) % len(LETTERS)
            new_character = LETTERS[new_index]

            if is_lower:
                new_character = new_character.lower()

            result += new_character
        else:
            result += character

    return result


def decrypt(message, key):
    return encrypt(message, -key)
