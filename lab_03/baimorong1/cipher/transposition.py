
def encrypt(text, columns):
    columns = int(columns)
    if columns < 2:
        raise ValueError("Number of columns must be at least 2.")

    result = []

    for col in range(columns):
        for index in range(col, len(text), columns):
            result.append(text[index])

    return ''.join(result)


def decrypt(ciphertext, columns):
    columns = int(columns)
    if columns < 2:
        raise ValueError("Number of columns must be at least 2.")

    length = len(ciphertext)
    rows = (length + columns - 1) // columns
    remainder = length % columns

    if remainder == 0:
        column_lengths = [rows] * columns
    else:
        column_lengths = [
            rows if col < remainder else rows - 1
            for col in range(columns)
        ]

    grid = []
    index = 0

    for col_length in column_lengths:
        grid.append(ciphertext[index:index + col_length])
        index += col_length

    result = []

    for row in range(rows):
        for col in range(columns):
            if row < len(grid[col]):
                result.append(grid[col][row])

    return ''.join(result)
