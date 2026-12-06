# Week 3 – Authentication and Access Control

## Aim
This week was about how to handle passwords and logins properly. The lab built up a login system step by step: checking password strength, hashing, salt and pepper, two-factor authentication with TOTP, a dictionary attack to show why fast hashes are a problem, and finally one class that puts it all together.

## What I Did
All six sections are in [`Week03_Authentication.ipynb`](Week03_Authentication.ipynb), with the output saved under each cell.

| Section | What I built |
|---|---|
| 1. Password strength | A password meter that scores length and character types, blocks common passwords and works out entropy |
| 2. Hashing | MD5, SHA-256 and bcrypt hashes, plus a timing test to compare how fast each one is |
| 3. Salt and pepper | A demo showing the same password with no salt, with a salt, and with salt + pepper |
| 4. TOTP 2FA | A `TOTPAuthenticator` class using pyotp, which makes a QR code I scanned with an authenticator app on my phone |
| 5. Brute force (challenge) | A dictionary attack on MD5 and SHA-256, and an extra test on bcrypt that the lab sheet didn't include |
| 6. Complete system | An `AuthenticationSystem` class with registration, login, 2FA and account lockout |

**To run:** `pip install bcrypt pyotp qrcode pillow`, then open the notebook in VS Code and click Run All.

## How It Works

**Password meter:** it gives a point each for reaching 8 and 12 characters, and one each for lowercase, uppercase, numbers and symbols, so the maximum is 6. If the password is on the common password list, the score goes straight to 0. Entropy is worked out as `length × log2(pool size)`, where the pool is the number of possible characters (26 for lowercase, 26 for uppercase, 10 for digits, 32 for symbols).

**Hashing:** MD5 and SHA-256 just turn the password into a fixed-length string. bcrypt does the same but slowly on purpose, and it creates its own random salt. The bcrypt result looks like `$2b$12$...`, where `2b` is the version, `12` is the work factor, the next 22 characters are the salt and the rest is the hash. To check a login, `bcrypt.checkpw()` takes the salt back out of the stored hash, hashes the attempt with it and compares the two.

**Salt and pepper:** a salt is random and different for every user, and is stored next to the hash. A pepper is one secret for the whole system that is not stored in the database. It's kept in the app's settings or an environment variable instead. My demo showed that:
- without a salt, the same password gives the same hash every time
- with a salt, the same password gives a different hash each time
- with a pepper, even the correct password doesn't match if you don't know the pepper

**TOTP:** the server and the phone both have the same secret key. Every 30 seconds they each combine the secret with the current time to make a 6-digit code, so they match without ever talking to each other. I set `valid_window=1` so a code from just before or after is still accepted, in case the phone's clock is slightly off.

**Complete system:** registration rejects weak passwords, hashes the password with bcrypt (plus the pepper) and gives the user their own TOTP secret. Login checks the password and then the TOTP code, and locks the account after 5 failed attempts.

## Results

**Password meter:**

| Password | Score | Entropy | Real strength |
|---|---|---|---|
| `Pass123` | 0/6 | ~42 bits | Common password, blocked |
| `MyP@ssw0rd` | 5/6 | ~66 bits | Rated strong, but it's just "mypassword" with letter swaps |
| `asdfghjkl` | 2/6 | ~42 bits | A keyboard row, so it would be guessed straight away |
| `CorrectHorseBatteryStaple` | 4/6 | ~143 bits | Actually strong, but marked down for having no numbers or symbols |
| `blue-Coffee-river-42!` | 6/6 | ~138 bits | Strong |

**Hash speed:** on my laptop, MD5 and SHA-256 each took about a microsecond per hash (over a million guesses a second on one core), while bcrypt with a work factor of 12 was thousands of times slower.

**Dictionary attack:** MD5 and SHA-256 hashes of `password` were cracked in well under a millisecond. Using my measured bcrypt speed, going through the full rockyou.txt list (about 14.3 million passwords) would take days for just one user, compared with a few seconds for SHA-256.

**Complete system:** a weak password was rejected, a strong one was accepted, the correct password + code logged in, a wrong code or password was refused, and the account locked after 5 failed attempts.

## Challenges & Fixes
When I first ran the notebook, the very first cell failed with:

```
ModuleNotFoundError: No module named 'bcrypt'
```

I had already run `pip install bcrypt pyotp qrcode pillow` in the terminal, so this confused me. The problem was that VS Code's notebook was using a different Python installation (the kernel) from the one `pip` installed the libraries into. Running `%pip install bcrypt pyotp qrcode pillow` in a notebook cell fixed it, because `%pip` always installs into the Python that the notebook is actually using. I then restarted the kernel and everything ran.

I also had a problem when adding the pepper to bcrypt. bcrypt only accepts passwords up to 72 bytes, so adding a long pepper to a long password could break it. I fixed this by running the password and pepper through HMAC-SHA256 first and base64-encoding the result, which always gives 44 bytes.

## Reflection
The main thing I learned is that for passwords, being slow is a good thing. That seemed backwards at first, because normally faster code is better. But if a hacker steals the database, the hash speed is basically their guessing speed. My timing test made this really clear: SHA-256 managed over a million guesses a second on one core, compared with only a few for bcrypt. The work factor can also be increased as computers get faster, which MD5 and SHA-256 can't do.

The password meter showed me how hard it is to measure password strength with simple rules. `MyP@ssw0rd` scored "Strong" even though cracking tools try those letter swaps automatically, while `CorrectHorseBatteryStaple` scored lower even though four random words is genuinely strong. The entropy formula assumes every character is random, which isn't how people choose passwords. This matches what I found in Week 1 with `Pa$$word123`, and it's why NIST now recommends length and checking against breached password lists instead of complexity rules.

Salt and pepper protect against different things. A salt stops rainbow tables and means each user has to be attacked separately. A pepper protects the hashes if only the database is stolen, because the pepper lives on the app server. Neither of them helps if the password is already on a wordlist, though. My bcrypt test still found `password` because it was in the list. Hashing and a strong password policy need to be used together.

2FA adds a layer that doesn't depend on the password at all. Even if a password is stolen, the attacker would still need the user's phone. TOTP is better than SMS codes because it can't be intercepted or SIM-swapped, but it can still be phished if a user types the code into a fake website. That's why passkeys and FIDO2 security keys, which only work on the real site, are now seen as the strongest option.

My complete system still has limits. The user database is only stored in memory, the lockout never unlocks (which means an attacker could lock people out on purpose), and the pepper has a default value in the code, which in a real system should only ever come from a secure config. Fixing these would be the next step if this were a real application.

**Note:** I didn't upload `totp_qr.png`, because the QR code contains the secret key. Anyone who scanned it could generate valid 2FA codes.
