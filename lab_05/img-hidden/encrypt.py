
import sys
from PIL import Image


def encode_image(image_path, message):
    img = Image.open(image_path).convert("RGB")
    width, height = img.size

    pixel_index = 0

    binary_message = ''.join(
        format(ord(char), '08b') for char in message
    )

    # Đánh dấu kết thúc thông điệp
    binary_message += '1111111111111110'

    if len(binary_message) > width * height * 3:
        print("Thông điệp quá dài so với ảnh!")
        return

    for row in range(height):
        for col in range(width):
            pixel = list(img.getpixel((col, row)))

            for color_channel in range(3):
                if pixel_index < len(binary_message):
                    pixel[color_channel] = (
                        pixel[color_channel] & ~1
                    ) | int(binary_message[pixel_index])

                    pixel_index += 1

            img.putpixel((col, row), tuple(pixel))

            if pixel_index >= len(binary_message):
                break

        if pixel_index >= len(binary_message):
            break

    encoded_image_path = 'encoded_image.png'
    img.save(encoded_image_path)

    print("Steganography complete. Encoded image saved as",
          encoded_image_path)


def main():
    if len(sys.argv) != 3:
        print("Usage: python encrypt.py <image_path> <message>")
        return

    image_path = sys.argv[1]
    message = sys.argv[2]

    encode_image(image_path, message)


if __name__ == "__main__":
    main()
