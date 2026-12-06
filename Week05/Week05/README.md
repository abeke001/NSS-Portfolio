# Week 5 – Web Security: Vulnerability Scanning

## Aim
This week was about web application vulnerability scanning: using an automated tool to find security weaknesses in a website by sending it lots of test requests and analysing the responses. I used **Wapiti**, a black-box scanner, against my own instance of **Google Gruyere**, a web app Google deliberately made vulnerable for security training. Then I checked the results by hand to see what the scanner got right and what it missed.

**Ethics:** I only scanned my own Gruyere instance, which exists for this purpose. Scanning a website without permission is illegal under the Computer Misuse Act 1990, even if you don't do anything with what you find.

## What I Did
Everything is in [`Week05_Web_Security.ipynb`](Week05_Web_Security.ipynb), with the output saved under each cell.

1. Installed Wapiti 3.3.5 (`pip install wapiti3`) and made my own Gruyere instance.
2. Ran Wapiti against my instance only, using `--scope folder` so it couldn't wander into other people's instances, and `--max-scan-time 600` as a safety limit.
3. Saved the report as JSON and wrote Python code to turn it into a summary table, a detailed list and a chart, instead of reading through the raw report.
4. Tested a reflected XSS bug manually in the browser to confirm it was real.

![Wapiti findings chart](wapiti_findings.png)

## How It Works
Wapiti is a **black-box** scanner, which means it doesn't look at the website's source code. It works like an outside attacker:

1. **Crawling:** it follows links and finds forms to build a list of pages and inputs.
2. **Attacking:** it runs a set of modules (XSS, SQL injection, command execution, file inclusion, redirects, SSRF, file upload and more). Each one sends crafted values (payloads) into every parameter it found.
3. **Analysing:** it checks the responses. For example, if a `<script>` payload comes back in the page unchanged, the input isn't being escaped, so the page is vulnerable to XSS.
4. **Passive checks:** it also looks at the HTTP headers on each response for missing security settings.

## Results
The scan took **0.8 minutes**, found **5 URLs and forms**, and reported **5 vulnerabilities**:

| Finding | Severity | Where | What it means |
|---|---|---|---|
| Reflected Cross Site Scripting | Medium | `snippets.gtl`, parameter `uid` | A script put in the `uid` parameter is sent back in the page and runs in the victim's browser |
| Content Security Policy not set | Low | Home page | No CSP to limit which scripts the browser is allowed to run, so XSS is easier to exploit |
| X-Frame-Options not set (clickjacking) | Low | Home page | The site can be loaded inside an invisible frame on another site to trick users into clicking things |
| Strict-Transport-Security not set | Low | Home page | Browsers aren't told to always use HTTPS, so a user could be downgraded to HTTP |
| X-Content-Type-Options not set | Low | Home page | Browsers may guess a file's type, which can let an uploaded file run as a script |

Wapiti also suppressed 15 similar header alerts on other pages, to keep the report readable.

The XSS request Wapiti used was:
```
GET /<my-id>/snippets.gtl?uid=<ScRiPt>alert('wooad6wumm')</sCrIpT>
```
The mixed capitals (`ScRiPt`) are there to get past filters that only block the lowercase word "script".

### Manual check
I confirmed the reflected XSS by hand, using the same `snippets.gtl` page and `uid` parameter that Wapiti flagged. I put a value into `uid` that the page copied into its HTML without escaping it, and it ran in my browser and showed my `GRUYERE_ID` cookie in an alert box.

This matters because reading `document.cookie` is exactly how a real attacker would steal a logged-in user's session. They could send the victim a link to this page, and when the victim opened it the injected code would run as them and send their cookie to the attacker's server. The alert box just proves the code can reach the cookie.

I also learned that *where* the input lands on the page changes whether it runs. My first attempt put a plain `<script>` tag into a part of the page that the browser builds with JavaScript, and modern browsers deliberately don't run script tags added that way, so nothing happened even though the tag was clearly injected (the page text came out blank where my tag was). The input was still unescaped and therefore still vulnerable. It just needed to land somewhere the browser would execute it. This shows why confirming a finding by hand matters: the same bug can look "safe" or "exploitable" depending on the exact spot, and a scanner reports it as one thing.

![Manual XSS check showing the cookie in an alert box](xss_manual_check.png)

## Challenges & Fixes
The first time I ran the setup cell, it crashed with:

```
UnicodeDecodeError: 'charmap' codec can't decode byte 0x90 in position 169
```

Wapiti had installed fine. The problem was that it prints a banner with special characters, and on Windows Python reads program output using the old `cp1252` encoding instead of UTF-8, so it couldn't understand those characters. I fixed it by telling `subprocess.run()` to use `encoding="utf-8"` and setting `PYTHONIOENCODING=utf-8` for Wapiti itself. The lab sheet warned that Wapiti can be awkward on Windows, and this was the reason.

I also noticed during the scan that the **SSL module was skipped** because `sslscan` isn't installed on my laptop, so Wapiti didn't test the site's HTTPS setup at all. The scanner doesn't stop or warn loudly about this. It's just one line in the output, so it would be easy to assume everything was tested when it wasn't.

## Reflection
The most important thing I learned is that **a clean scan doesn't mean a secure site.** Google Gruyere is full of known bugs: stored XSS in snippets, cross-site request forgery, path traversal, information disclosure, weak access control and more. Wapiti found only one real code vulnerability, plus four missing headers. It only crawled 5 URLs, because most of Gruyere's features are behind a login, and Wapiti wasn't given an account. It also can't understand the app's logic. It doesn't know that a normal user shouldn't be able to edit someone else's profile, for example. These are false negatives, and they're more dangerous than false positives because they give people false confidence.

Missing security headers sound minor, but they matter. A **Content Security Policy** would have limited the damage from the XSS bug Wapiti found, by stopping the browser from running inline scripts. This links to defence in depth from Week 4. Even if the code has a bug, the next layer can stop it being exploited.

Automated scanners are still useful. In under a minute, Wapiti confirmed a real XSS bug and listed every missing header, which would take much longer by hand. That makes them good for regular checks, for example in a CI/CD pipeline after every update. But they should be used together with manual testing, code review and authenticated scans that log in as a user. Manual testing is what a penetration tester adds on top of the tool.

I also noticed Wapiti's SSRF module contacted an outside server (`wapiti3.ovh`) to check its results. That's how it detects SSRF, but it means the scanner sends data about your target to a third party, which some organisations wouldn't allow. It shows you need to understand what a security tool actually does before running it on a real system.

Finally, the ethics point from the lab sheet is important. The exact same scan that's legal on my own Gruyere instance would be a criminal offence against a real website without written permission, which is why penetration testers always agree a scope in writing before they start.
