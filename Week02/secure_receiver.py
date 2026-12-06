# secure_receiver.py
# Improved receiver: rejects tampered messages and never unpickles network data.
import socket
import json
import base64
import struct
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAX_SIZE = 64 * 1024   # refuse oversized payloads (basic DoS protection)

def recv_exact(conn, n):
    data = b""
    while len(data) < n:
        chunk = conn.recv(n - len(data))
        if not chunk:
            raise ConnectionError("Connection closed early")
        data += chunk
    return data

with open("private_key.pem", "rb") as f:
    private_key = serialization.load_pem_private_key(f.read(), password=None)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind(("localhost", 65432))
    s.listen()
    print("Waiting for connection...")
    conn, addr = s.accept()
    with conn:
        print(f"Connected by {addr}")
        (length,) = struct.unpack(">I", recv_exact(conn, 4))
        if length > MAX_SIZE:
            raise ValueError(f"Payload too large ({length} bytes) - rejected")
        payload = json.loads(recv_exact(conn, length))

encrypted_key = base64.b64decode(payload["key"])
nonce = base64.b64decode(payload["nonce"])
ciphertext = base64.b64decode(payload["ciphertext"])

aes_key = private_key.decrypt(
    encrypted_key,
    padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                 algorithm=hashes.SHA256(), label=None),
)

try:
    message = AESGCM(aes_key).decrypt(nonce, ciphertext, None)
    print("Decrypted message:", message.decode())
except InvalidTag:
    print("REJECTED: message was modified in transit (authentication failed)")
