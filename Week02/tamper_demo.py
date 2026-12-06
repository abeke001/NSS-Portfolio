# tamper_demo.py
# Shows why the lab's AES-CFB mode is not enough: an attacker can change
# the ciphertext and the receiver decrypts it without noticing.
# AES-GCM detects the same change.
import os
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

message = b"Transfer to Alice: GBP 100"
key = os.urandom(32)

# ---- AES-CFB (lab version) ----
iv = os.urandom(16)
enc = Cipher(algorithms.AES(key), modes.CFB(iv)).encryptor()
ct = bytearray(enc.update(message) + enc.finalize())

# Attacker knows the message format, so XORs "100" into "900"
# without knowing the key (bit-flipping attack)
pos = message.index(b"100")
ct[pos] ^= ord("1") ^ ord("9")

dec = Cipher(algorithms.AES(key), modes.CFB(iv)).decryptor()
result = dec.update(bytes(ct)) + dec.finalize()
print("CFB original :", message)
print("CFB received :", result[:len(message)], "<- changed, no error raised")

# ---- AES-GCM (improved version) ----
nonce = os.urandom(12)
ct2 = bytearray(AESGCM(key).encrypt(nonce, message, None))
ct2[pos] ^= ord("1") ^ ord("9")
try:
    AESGCM(key).decrypt(nonce, bytes(ct2), None)
except InvalidTag:
    print("GCM received : REJECTED - tampering detected")
