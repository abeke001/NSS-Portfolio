# secure_sender.py
# Improved sender: AES-GCM (encryption + integrity), no pickle, length-prefixed framing.
import socket
import os
import json
import base64
import struct
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def b64(data):
    return base64.b64encode(data).decode()

with open("public_key.pem", "rb") as f:
    public_key = serialization.load_pem_public_key(f.read())

message = input("Message to send: ").encode()

# AES-256-GCM: encrypts AND produces an authentication tag
aes_key = AESGCM.generate_key(bit_length=256)
nonce = os.urandom(12)                      # 96-bit nonce, never reused with the same key
ciphertext = AESGCM(aes_key).encrypt(nonce, message, None)

# Wrap the AES key with the receiver's RSA public key (OAEP padding)
encrypted_key = public_key.encrypt(
    aes_key,
    padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                 algorithm=hashes.SHA256(), label=None),
)

# JSON instead of pickle: it can only ever produce data, never run code
payload = json.dumps({"key": b64(encrypted_key), "nonce": b64(nonce),
                      "ciphertext": b64(ciphertext)}).encode()

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.connect(("localhost", 65432))
    s.sendall(struct.pack(">I", len(payload)) + payload)   # 4-byte length prefix

print(f"Sent {len(payload)} bytes (encrypted).")
