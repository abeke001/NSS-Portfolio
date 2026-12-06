# Week 4 – Malicious Software

## Aim
This week was about how malware spreads and how defenders can detect it. Instead of using real malware, the lab simulates its behaviour so it can be studied safely. I built a file integrity checker, a change detector, a signature scanner, a worm simulation and a network monitor that puts several of these ideas together.

## What I Did
Everything is in [`Week04_Malicious_Software.ipynb`](Week04_Malicious_Software.ipynb), with the output saved under each cell.

| Section | What I built |
|---|---|
| 1. File integrity checker | Hashes every file in a folder with SHA-256 and saves a baseline CSV (file name, hash, time) |
| 2. Detecting changes | Compares current hashes with the baseline to find modified, deleted and new files. I added automatic restore from backup and quarantine for unknown files |
| 3. Signature scanner | Scans files for suspicious patterns like `eval(` and `base64.b64decode`, and tests what it misses |
| 4. Worm simulation | Simulates a worm spreading across 1,000 hosts and compares scan rates, local subnet scanning and rate limiting |
| 5. Network anomaly monitor | Flags processes making too many connections, contacting lots of hosts, using odd ports or talking to known bad IPs, and logs alerts to a file |

**To run:** `pip install matplotlib psutil`, then open the notebook in VS Code and click Run All. It creates its own test files, so nothing else is needed.

### Worm simulation result
![Worm propagation graph](worm_propagation.png)

## How It Works

**Integrity checker:** each file is read in 4 KB chunks and fed into SHA-256, so even big files don't fill up memory. The hashes are saved to `baseline.csv`. Later, the files are hashed again and compared with the baseline. A different hash means the file changed, a missing file means it was deleted, and a file that isn't in the baseline is new.

**Signature scanner:** it uses regular expressions to search each file's text for the patterns in the `SIGNATURES` list. If any match, the file is flagged.

**Worm simulation:** 70% of the 1,000 hosts are vulnerable. Each step, every infected host picks random addresses to scan, and any vulnerable host it hits becomes infected and starts scanning too. For the local subnet version, 80% of scans pick an address in the host's own group of 50. For rate limiting, 80% of scan attempts are blocked.

**Network monitor:** it groups connections by process and checks each one against limits: more than 20 connections, more than 10 different hosts, ports other than 80/443/53, or a known malicious IP. Each alert gets a severity level and is written to `security_alerts.log` with a timestamp.

## Results

**Change detection:** the checker found all four changes I made:

```
[MODIFIED] app.py
[MODIFIED] config.ini
[DELETED ] report.txt
[NEW     ] update_helper.py
```

The `config.ini` change was the interesting one. I changed it so the file size stayed at exactly 31 bytes, and set the modified time back to the original, so checking size or date would have missed it completely. The hash still caught it. After the automatic restore, all 5 files were back to OK and the unknown file was moved to quarantine.

**Signature scanner:**

| File | Result | Correct? |
|---|---|---|
| `suspicious_dropper.py` | Flagged | Yes |
| `calculator.py` | Clean | Yes |
| `backup_script.py` | Flagged for `import os` | No: false positive |
| `obfuscated_dropper.py` | Clean | No: false negative, same behaviour as the dropper |

**Worm simulation:**

| Scenario | 50% infected at step | Final infected |
|---|---|---|
| 1 scan per step | 11 | 700 (all) |
| 2 scans per step | 8 | 700 (all) |
| 1 scan, local subnet first | 14 | 700 (all) |
| 2 scans, rate limited (80% blocked) | 31 | 652 |

**Network monitor:** on the simulated traffic, it raised four alerts against the fake `svch0st.exe` process (connecting to a known bad IP, 61 connections, 52 different hosts and unusual ports 445 and 4444), and none against the normal browser and update traffic.

## Challenges & Fixes
My first version of the change detector only compared file sizes and modified times, because I thought that would be enough to tell if a file had changed. When I tested it with the `config.ini` change, it said the file was fine, because I had kept the size the same and reset the timestamp with `os.utime()`. I left this first attempt (`metadata_check`) in the notebook so you can see it marking `config.ini` as OK. Switching to comparing SHA-256 hashes fixed this straight away. It showed me in practice why the lab says to use hashes, and how easy it is for malware to fake file metadata.

I also had a problem with the network monitor on my own laptop. When I ran it on my real connections with `psutil`, normal programs got "unusual port" alerts, because plenty of legitimate apps don't use ports 80, 443 or 53. I left this as a MEDIUM alert instead of HIGH, because one odd port on its own isn't very suspicious. It's the combination of things, like the fake `svch0st.exe` showing four warning signs at once, that really matters.

## Reflection
The biggest thing I learned this week is that no single detection method is enough. Each one I built had a clear weakness. The signature scanner missed the obfuscated file just because a word was split in two, and it flagged a normal backup script because it used `import os`. Polymorphic and metamorphic malware changes its code every time, so it has no fixed pattern at all. The integrity checker catches any change, including brand new malware, but it can't tell a virus from a legitimate update, and a rootkit at kernel level could feed it a clean copy of the file. The network monitor catches behaviour, but has to balance being sensitive enough to catch attacks without flooding the team with false alarms. Used together, they cover each other's gaps. This is what defence in depth means.

The worm simulation made it clear how quickly things get out of control. With 2 scans per step, the whole network was infected by around step 12. The S-shaped curve means there's only a short window early on where defenders can do anything. Rate limiting had by far the biggest effect: it didn't stop the worm, but it pushed the 50% point from step 8 back to step 31, which gives a security team much more time to patch and isolate machines. Normal programs rarely connect to lots of new addresses quickly, so this kind of limit hardly affects real users. That's the idea behind Williamson's "virus throttle".

This links back to Week 1. In the CIA Triad case studies, the Dyn attack used the Mirai botnet, which spread in a similar way through IoT devices with default passwords, and Stuxnet spread through USB drives to reach an offline network. The lab's key takeaways match what I found there too: most real outbreaks get in through unpatched systems or human mistakes (WannaCry used a vulnerability that had been patched two months earlier), so keeping systems updated and training users matter just as much as detection tools.

My prototypes are simplified. The integrity checker stores its baseline on the same machine it's protecting, so malware could just edit the baseline. In a real system it should be stored read-only or on another server. The network monitor also uses fixed limits, whereas real tools learn what's normal for each machine over time.
