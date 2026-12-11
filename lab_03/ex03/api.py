
from flask import Flask, request, jsonify
from cipher.ecc import ECCipher

app = Flask(__name__)

ecc_cipher = ECCipher()


@app.route('/api/ecc/generate_keys', methods=['GET'])
def ecc_generate_keys():
    try:
        ecc_cipher.generate_keys()
        return jsonify({
            'message': 'Keys generated successfully'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/ecc/sign', methods=['POST'])
def ecc_sign():
    try:
        data = request.get_json()
        message = data['message']

        private_key, public_key = ecc_cipher.load_keys()
        signature = ecc_cipher.sign(message, private_key)

        return jsonify({
            'signature': signature.hex()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400


@app.route('/api/ecc/verify', methods=['POST'])
def ecc_verify():
    try:
        data = request.get_json()
        message = data['message']
        signature_hex = data['signature']

        private_key, public_key = ecc_cipher.load_keys()
        signature = bytes.fromhex(signature_hex)

        is_verified = ecc_cipher.verify(
            message, signature, public_key
        )

        return jsonify({
            'is_verified': is_verified
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)
