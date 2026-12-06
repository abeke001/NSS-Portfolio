# Week 2 – Encrypted Socket Communication (RSA + AES)

## Aim
This week was about sending an encrypted message between two Python programs over a socket. The lab uses hybrid encryption, which means RSA is used to share a key and AES is used to encrypt the actual message. After getting it working I also wanted to see how secure it really was, so I tested it and made an improved version.

## What I Did

| File | What it does |
|---|---|
| [`generate_keys.py`](generate_keys.py) | Makes an RSA-2048 key pair and saves it as two PEM files |
| [`receiver.py`](receiver.py) | The server. It waits for a connection, decrypts the AES key with the private key, then decrypts the message |
| [`sender.py`](sender.py) | The client. It encrypts the message with AES-256, encrypts the AES key with RSA and sends both |
| [`tamper_demo.py`](tamper_demo.py) | Extra script I added to test whether an encrypted message can be changed without the receiver noticing |
| [`secure_sender.py`](secure_sender.py) / [`secure_receiver.py`](secure_receiver.py) | My improved version (AES-GCM, JSON instead of pickle, length-prefixed messages) |

**How to run it:** install the library with `pip install cryptography`, run `generate_keys.py` once, start `receiver.py` in one terminal and then run `sender.py` in another.

### Evidence
![Receiver and sender running](screenshots/lab_run.png)
![Tamper demo](screenshots/tamper_demo.png)

## How It Works
First, `generate_keys.py` creates the two keys. The public key can be given to anyone, but the private key has to stay with the receiver.

When the sender runs, it creates a random 256-bit AES key and IV using `os.urandom()` and encrypts the message with them. It then encrypts that AES key using the receiver's public key (with OAEP padding). Everything gets bundled up and sent over TCP to port 65432.

The receiver does it in reverse. It uses its private key to get the AES key back, then uses the AES key to decrypt the message.

The reason for using both algorithms is that RSA is slow and can only encrypt small amounts of data (roughly 190 bytes with a 2048-bit key and OAEP), so it can't really be used for whole messages. AES is fast, but both sides need the same key, and you can't just send that in the open. Using RSA to send the AES key solves both problems. HTTPS works on the same basic idea.

## Testing the Security
The lab code does keep the message secret, so someone sniffing the traffic would only see random-looking bytes. But when I looked at it more closely I found a few problems:

| Problem | Why it matters | What I changed |
|---|---|---|
| AES-CFB doesn't check integrity | Someone can change the ciphertext and the receiver will still accept it. My tamper demo changed "GBP 100" into "GBP 900" without ever knowing the key. | Switched to AES-GCM, which adds an authentication tag, so any change gets rejected. |
| `pickle.loads()` is used on data from the network | Unpickling data you don't trust can run code, so anyone who can connect to the port could potentially take over the receiver. | Used JSON with base64 instead, since JSON can only hold data. |
| No limit on message size | The receiver keeps reading until the connection closes, so someone could send a huge amount of data and use up memory. | Added a 4-byte length at the start of each message and a 64 KB limit. |
| No way to know who sent the message | Anyone with the public key can send one. | I didn't fix this one. It would need digital signatures. |

Something I noticed while running it: the library printed a `CryptographyDeprecationWarning` saying CFB has been moved into its "decrepit" module, so even the library authors don't recommend it anymore.

### Tamper demo output
```
CFB original : b'Transfer to Alice: GBP 100'
CFB received : b'Transfer to Alice: GBP 900' <- changed, no error raised
GCM received : REJECTED - tampering detected
```

## Challenges & Fixes
The first time I ran it, I started `sender.py` before `receiver.py` and got this error:

```
ConnectionRefusedError: [WinError 10061] No connection could be made because the target machine actively refused it
```

At first I thought something was wrong with the code, but the problem was the order I ran them in. The sender tries to connect straight away, and nothing was listening on port 65432 yet, so the connection was refused. Starting `receiver.py` first and waiting for "Waiting for connection..." before running the sender fixed it. It made me realise the server always has to be listening before a client can connect, and that the scripts don't handle this nicely. A better sender would catch the error and print a clear message, or try again after a few seconds.

## Reflection
The main thing I took from this lab is that encrypting something doesn't automatically make it secure. The lab code keeps the message confidential, but in Week 1 we looked at the CIA Triad, and this code does nothing for integrity. My tamper demo showed that someone who can't read a message can still change it, which in a payment situation could be worse than just reading it. Authenticated encryption like AES-GCM fixes this, and I found out that TLS 1.3 only allows this kind of cipher.

The pickle issue surprised me most. The biggest risk in the code wasn't the encryption at all, it was how the data was loaded. RSA and AES don't help if the receiver ends up running an attacker's code before it even decrypts anything.

My improved version still isn't perfect. It can't prove who sent the message, the private key is saved on disk without a password, and an old message could be captured and sent again (a replay attack). Fixing all of that properly would take a lot of work, which made me understand why people say you should use an existing protocol like TLS instead of making your own.

**Note:** I didn't upload the `.pem` key files, because putting a private key in a public repo would let anyone decrypt the messages.
