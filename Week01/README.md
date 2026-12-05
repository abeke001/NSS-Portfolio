# Week 1 – Environment Setup & Python Basics

## Aim
Set up a Python development environment (VS Code, Python and Jupyter extensions) and practise the core Python features used later in the module: data types, conditions, loops and functions. The final three exercises apply these to security problems: password strength, the Caesar cipher and input handling in a small game.

## What I Did
- Installed VS Code with the Python and Jupyter extensions, selected the base Python interpreter and ran `print('Hello World')` to check the setup worked.
- Completed all eight exercises in [`Week01_Python_Fundamentals.ipynb`](Week01_Python_Fundamentals.ipynb):

| Exercise | Topic |
| 1 | Arithmetic operators (`+ - * / % **`) |
<img width="166" height="83" alt="image" src="https://github.com/user-attachments/assets/fa21bd18-effa-46b5-809e-35c23e41b5c4" />

| 2 | Lists, tuples, dictionaries, sets and strings |
<img width="338" height="72" alt="image" src="https://github.com/user-attachments/assets/d0a67621-b541-40c7-b00e-4e43fc862c2a" />

| 3 | Conditions with user input |
<img width="789" height="423" alt="image" src="https://github.com/user-attachments/assets/a5741221-5c85-41dc-852a-c32b9ecf5863" />

| 4 | `for` and `while` loops, including the Fibonacci sequence |
<img width="165" height="60" alt="image" src="https://github.com/user-attachments/assets/bbb43db1-1685-44ba-94c4-f3cd849b7061" />

| 5 | Functions: sum, largest value, vowel count |
<img width="49" height="42" alt="image" src="https://github.com/user-attachments/assets/c60ddbe4-fe80-485c-9089-96ef09496e02" />

| 6 | Password strength checker |
<img width="592" height="56" alt="image" src="https://github.com/user-attachments/assets/1d6faeb5-ddb6-44e4-9e47-94530c9b9cd9" />

| 7 | Caesar cipher encrypt/decrypt, plus a brute-force attack |
<img width="91" height="50" alt="image" src="https://github.com/user-attachments/assets/112c4404-d4d7-43c8-8eae-f5d8ba44f431" />

| 8 | Hangman game |
<img width="305" height="317" alt="image" src="https://github.com/user-attachments/assets/f861df8b-81d2-475e-823f-6619b18985f9" />


### Evidence for week one Quiz
<img width="505" height="313" alt="image" src="https://github.com/user-attachments/assets/292e573f-e6b6-457e-9b5f-280a6c1d39db" />

## How It Works
**Password checker:** checks the password against four rules (length, uppercase, lowercase, special character) using `len()`, `isupper()`, `islower()` and the `in` keyword. It collects every rule the password fails and reports them all together, so the user can fix everything in one go.

**Caesar cipher:** each letter is converted to a position from 0 to 25 with `ord()`, shifted by the key, wrapped round with `% 26` and turned back into a letter with `chr()`. Decryption is the same operation with the key made negative. Characters that aren't letters are left unchanged.

**Input validation:** the vowel checker and Hangman both reject unexpected input, such as empty input, digits or more than one character, instead of crashing or behaving wrongly.

## Challenges & Fixes
- In the Caesar cipher, shifting near the end of the alphabet at first produced symbols instead of letters. Subtracting `ord('A')` before shifting and applying `% 26` fixed the wrap-around.

## Reflection
This lab looked like basic Python practice, but two exercises raised real security points.

The password checker accepts `Pa$$word123` as "strong", even though it is one of the most common passwords and would appear in any attacker's wordlist. Composition rules measure what characters a password contains, not how hard it is to guess. This is why NIST SP 800-63B moved away from complexity rules and towards password length and checks against lists of breached passwords. A better version of my checker would also compare passwords against a breached-password list.

The Caesar cipher shows why key space matters. With only 25 possible keys, my brute-force loop recovered the message instantly, and frequency analysis would break it even without trying every key. This is Kerckhoffs's principle in action: the algorithm is public, so security has to rest entirely on the key, and the key space must be too large to search. That is the gap between a Caesar cipher and modern ciphers such as AES-256.

Finally, the input checks I added to Hangman and the vowel checker are a small version of a core secure-coding rule: never trust user input. This will matter more in later weeks, when the programs handle network data.
