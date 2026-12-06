# Week 7 – Penetration Testing: Reconnaissance and Scanning

## Aim
This week was about the early stages of a penetration test (pen test): the information-gathering and scanning you do before you'd ever try to break into anything. I used Python to do passive reconnaissance, read a website's headers like an outside attacker would, scan ports on my own machine, and look at how Nmap is used for service detection.

## Ethics
Pen testing tools are only legal on systems you own or have written permission to test. Using them on anything else breaks the Computer Misuse Act 1990. So in this lab I kept the passive recon to public lookups that never touch the target, and I only ever pointed the port scanner at `127.0.0.1`, which is my own computer. I didn't scan anyone else's machine or the university network.

## What I Did
Everything is in [`Week07_Penetration_Testing.ipynb`](Week07_Penetration_Testing.ipynb), with the output saved under each cell.

| Section | What it does |
|---|---|
| 1. Passive recon | Looks up a domain's IP and which network/organisation owns it, using a public API, without touching the target |
| 2. Black box scanning | Reads a website's HTTP headers to see what server software it's running |
| 3. Port scanner | A simple TCP port scanner that I ran only against my own machine |
| 4. Nmap | How Nmap is used to detect the service and version on each open port |

**To run:** `pip install requests python-nmap`, then open the notebook in VS Code and Run All. Section 4 also needs the Nmap program itself (from nmap.org), which I'll come back to.

## How It Works

**Passive recon:** the code does a DNS lookup to turn a domain name into an IP address, then asks a public info service who owns that IP. It's "passive" because the answers come from public records, not from the target's own server, so the target never knows anyone looked. Real WHOIS goes further and can show who registered a domain and when it expires.

**Black box scanning:** `requests.head()` asks a website just for its headers, not the whole page. The `Server` and `X-Powered-By` headers can reveal the exact software a site runs, which is the first thing an attacker would look up for known bugs. The same output also shows which security headers are missing, which is useful for defenders.

**Port scanner:** for each port, the code tries to open a normal TCP connection with `connect_ex()`. If it returns 0, something is listening on that port. An open port is a possible way in, so finding them is an early step in a pen test.

**Nmap:** Nmap does the same port scanning but adds service and version detection (`-sV`) and can even guess the operating system. The `python-nmap` library lets you run it from Python and read the results.

## Challenges & Fixes
Section 4 wouldn't run at first and gave this error:

```
PortScannerError: nmap program was not found in path
```

This confused me because I'd already run `pip install python-nmap` and it installed fine. The reason is that `python-nmap` is only a Python wrapper. It doesn't contain Nmap itself. It just runs the real Nmap program in the background and reads what it prints. The actual Nmap program is a separate download from nmap.org, and I didn't have it installed. So the library was there but had nothing to drive.

I changed the code so that if the Nmap program isn't installed, it prints a clear message explaining that instead of crashing with a red error. This also taught me something real about how these tools fit together: a lot of security "libraries" in Python are really just wrappers around separate command-line tools, so installing the Python package isn't always enough.

## Reflection
The thing that stuck with me most is how much an attacker can find out before doing anything that would show up in a log. The passive recon in Section 1 never touches the target at all, and the header check in Section 2 is just one normal-looking request, yet together they can tell you the hosting provider, the rough location, the web server software and which security protections are missing. This is why the first phase of a pen test is called reconnaissance and why attackers spend so much time on it. By the time they do anything noisy, they already have a plan.

It also made the methodology from the lecture click into place. Each section is one step of the standard process: recon, then scanning, then (if you had permission and a reason) vulnerability assessment and exploitation. I deliberately stopped at scanning, because the next steps would mean actually attacking a system, and doing that to anything I don't own would be illegal. That line between "looking" and "touching" is the whole point of the ethics rules, and writing the code myself made it obvious how easy it would be to cross it without thinking.

Finally, it connected back to earlier weeks. The missing security headers I saw in Section 2 are the same ones Wapiti flagged in Week 5, and the open-port scanning is the other side of the worm simulation in Week 4, where worms spread by scanning for open ports to attack. Seeing it from the attacker's side this week made the defences from the earlier weeks make more sense. You can't defend against scanning and recon properly until you understand how little effort it takes to do.

A pen test isn't a "magic bullet", as the lab sheet put it. It's one check among many, and it only tells you about the weaknesses someone thought to look for, at one point in time.
