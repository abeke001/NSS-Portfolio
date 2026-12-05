# Week 1 – Environment Setup & Python Basics

## Aim
This week had three parts:
1. **Python fundamentals:** set up VS Code and Jupyter, and practise the core Python used later in the module.
2. **CIA Triad workshop:** analyse six real-world attacks against Confidentiality, Integrity and Availability.
3. **Career readiness:** research entry-level roles and assess my skills gap.

## What I Did
- Installed VS Code with the Python and Jupyter extensions, selected the base Python interpreter and ran `print('Hello World')` to check the setup worked.
- Analysed six real-world incidents against the CIA Triad: [CIA_Triad_Analysis.md](CIA_Triad_Analysis.md)
- Researched graduate data analyst roles and completed a skills gap analysis: [Career_Readiness.md](Career_Readiness.md)
- Completed all eight Python exercises in [`Week01_Python_Fundamentals.ipynb`](Week01_Python_Fundamentals.ipynb):

| Exercise | Topic |
|---|---|
| 1 | Arithmetic operators (`+ - * / % **`) |
| 2 | Lists, tuples, dictionaries, sets and strings |
| 3 | Conditions with user input |
| 4 | `for` and `while` loops, including the Fibonacci sequence |
| 5 | Functions: sum, largest value, vowel count |
| 6 | Password strength checker |
| 7 | Caesar cipher encrypt/decrypt, plus a brute-force attack |
| 8 | Hangman game |

### Evidence
All outputs are saved in the notebook.

## How It Works
**Password checker:** checks the password against four rules (length, uppercase, lowercase, special character) using `len()`, `isupper()`, `islower()` and the `in` keyword. It collects every rule the password fails and reports them all together, so the user can fix everything in one go.

**Caesar cipher:** each letter is converted to a position from 0 to 25 with `ord()`, shifted by the key, wrapped round with `% 26` and turned back into a letter with `chr()`. Decryption is the same operation with the key made negative. Characters that aren't letters are left unchanged.

**Input validation:** the vowel checker and Hangman both reject unexpected input, such as empty input, digits or more than one character, instead of crashing or behaving wrongly.

## Challenges & Fixes
- *[Add anything that actually went wrong for you, e.g. the interpreter not being selected, the Jupyter kernel prompt, or an error you debugged.]*
- In the Caesar cipher, shifting near the end of the alphabet at first produced symbols instead of letters. Subtracting `ord('A')` before shifting and applying `% 26` fixed the wrap-around.

## Weekly Quiz
Score: [X/Y]

<img width="442" height="260" alt="image" src="https://github.com/user-attachments/assets/6811afec-7c4f-43d3-b95c-0fa346a04489" />


## Reflection
This lab looked like basic Python practice, but two exercises raised real security points.

The password checker accepts `Pa$$word123` as "strong", even though it is one of the most common passwords and would appear in any attacker's wordlist. Composition rules measure what characters a password contains, not how hard it is to guess. This is why NIST SP 800-63B moved away from complexity rules and towards password length and checks against lists of breached passwords. A better version of my checker would also compare passwords against a breached-password list.

The Caesar cipher shows why key space matters. With only 25 possible keys, my brute-force loop recovered the message instantly, and frequency analysis would break it even without trying every key. This is Kerckhoffs's principle in action: the algorithm is public, so security has to rest entirely on the key, and the key space must be too large to search. That is the gap between a Caesar cipher and modern ciphers such as AES-256.

Finally, the input checks I added to Hangman and the vowel checker are a small version of a core secure-coding rule: never trust user input. This will matter more in later weeks, when the programs handle network data.

The CIA Triad workshop showed that most real attacks affect more than one principle. SolarWinds, for example, used an integrity attack to achieve a confidentiality goal. Many of the incidents also began with basic failures such as missing patches, default passwords or no MFA, not advanced techniques. My full analysis is in [CIA_Triad_Analysis.md](CIA_Triad_Analysis.md).
