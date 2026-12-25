
def create_matrix(key):
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    key = ''.join(c.upper() for c in key if c.isalpha())
    key = key.replace("J", "I")

    chars = []
    for char in key + alphabet:
        if char not in chars:
            chars.append(char)

    return [chars[i:i + 5] for i in range(0, 25, 5)]


def find_position(matrix, char):
    for row in range(5):
        for col in range(5):
            if matrix[row][col] == char:
                return row, col
    raise ValueError("Invalid character in Playfair text.")


def prepare_text(text):
    text = ''.join(c.upper() for c in text if c.isalpha())
    text = text.replace("J", "I")

    pairs = []
    i = 0

    while i < len(text):
        first = text[i]

        if i + 1 >= len(text):
            second = 'X' if first != 'X' else 'Q'
            i += 1
        elif text[i + 1] == first:
            second = 'X' if first != 'X' else 'Q'
            i += 1
        else:
            second = text[i + 1]
            i += 2

        pairs.append(first + second)

    return pairs


def encrypt(text, key):
    matrix = create_matrix(key)
    pairs = prepare_text(text)
    result = []

    for pair in pairs:
        r1, c1 = find_position(matrix, pair[0])
        r2, c2 = find_position(matrix, pair[1])

        if r1 == r2:
            result.append(matrix[r1][(c1 + 1) % 5])
            result.append(matrix[r2][(c2 + 1) % 5])
        elif c1 == c2:
            result.append(matrix[(r1 + 1) % 5][c1])
            result.append(matrix[(r2 + 1) % 5][c2])
        else:
            result.append(matrix[r1][c2])
            result.append(matrix[r2][c1])

    return ''.join(result)


def decrypt(ciphertext, key):
    matrix = create_matrix(key)
    text = ''.join(c.upper() for c in ciphertext if c.isalpha())
    text = text.replace("J", "I")

    if len(text) % 2 != 0:
        raise ValueError("Playfair ciphertext must have an even number of letters.")

    result = []

    for i in range(0, len(text), 2):
        r1, c1 = find_position(matrix, text[i])
        r2, c2 = find_position(matrix, text[i + 1])

        if r1 == r2:
            result.append(matrix[r1][(c1 - 1) % 5])
            result.append(matrix[r2][(c2 - 1) % 5])
        elif c1 == c2:
            result.append(matrix[(r1 - 1) % 5][c1])
            result.append(matrix[(r2 - 1) % 5][c2])
        else:
            result.append(matrix[r1][c2])
            result.append(matrix[r2][c1])

    return ''.join(result)
