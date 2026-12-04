
from flask import Flask, request, jsonify
from cipher.caesar.caesar_cipher import encrypt, decrypt

app = Flask(__name__)


@app.route('/')
def home():
    return "Caesar Cipher API is running!"


@app.route('/encrypt', methods=['POST'])
def encrypt_message():
    data = request.get_json()

    message = data.get('message', '')
    key = int(data.get('key', 0))

    result = encrypt(message, key)

    return jsonify({
        'original_message': message,
        'encrypted_message': result
    })


@app.route('/decrypt', methods=['POST'])
def decrypt_message():
    data = request.get_json()

    message = data.get('message', '')
    key = int(data.get('key', 0))

    result = decrypt(message, key)

    return jsonify({
        'encrypted_message': message,
        'decrypted_message': result
    })


if __name__ == '__main__':
    app.run(debug=True)
