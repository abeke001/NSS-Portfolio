# generate_keys.py
# Generates an RSA-2048 key pair and saves it to PEM files (run once).
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

# Generate private key (65537 is the standard public exponent)
private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

# Save private key - kept by the receiver only
with open("private_key.pem", "wb") as f:
    f.write(
        private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
    )

# Save public key - can be shared with anyone who wants to send a message
public_key = private_key.public_key()
with open("public_key.pem", "wb") as f:
    f.write(
        public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
    )

print("Keys saved: private_key.pem, public_key.pem")
