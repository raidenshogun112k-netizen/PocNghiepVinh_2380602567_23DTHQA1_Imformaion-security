
def encrypt(text, rails):
    rails = int(rails)
    if rails < 2:
        raise ValueError("Rails must be at least 2.")

    fence = ['' for _ in range(rails)]
    row = 0
    direction = 1

    for char in text:
        fence[row] += char

        if row == 0:
            direction = 1
        elif row == rails - 1:
            direction = -1

        row += direction

    return ''.join(fence)


def decrypt(ciphertext, rails):
    rails = int(rails)
    if rails < 2:
        raise ValueError("Rails must be at least 2.")

    pattern = []
    row = 0
    direction = 1

    for _ in ciphertext:
        pattern.append(row)

        if row == 0:
            direction = 1
        elif row == rails - 1:
            direction = -1

        row += direction

    counts = [pattern.count(r) for r in range(rails)]
    rail_chars = []
    index = 0

    for count in counts:
        rail_chars.append(list(ciphertext[index:index + count]))
        index += count

    positions = [0] * rails
    result = []

    for rail in pattern:
        result.append(rail_chars[rail][positions[rail]])
        positions[rail] += 1

    return ''.join(result)
