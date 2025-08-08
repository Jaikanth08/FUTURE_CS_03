import base64
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

def encrypt_file(file_data, master_key):
    file_key = get_random_bytes(32)  # 256-bit key
    cipher = AES.new(file_key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(file_data)

    master_cipher = AES.new(master_key, AES.MODE_GCM)
    wrapped_key, key_tag = master_cipher.encrypt_and_digest(file_key)

    return {
        "ciphertext": ciphertext,
        "nonce": cipher.nonce,
        "tag": tag,
        "wrapped_key": wrapped_key,
        "wrapped_nonce": master_cipher.nonce,
        "wrapped_tag": key_tag
    }

def decrypt_file(enc_data, master_key):
    master_cipher = AES.new(master_key, AES.MODE_GCM, nonce=enc_data["wrapped_nonce"])
    file_key = master_cipher.decrypt_and_verify(enc_data["wrapped_key"], enc_data["wrapped_tag"])

    cipher = AES.new(file_key, AES.MODE_GCM, nonce=enc_data["nonce"])
    plaintext = cipher.decrypt_and_verify(enc_data["ciphertext"], enc_data["tag"])
    return plaintext

def b64encode(data):
    return base64.b64encode(data).decode()

def b64decode(data):
    return base64.b64decode(data)
