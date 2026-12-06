# Week 8 – Static Malware Analysis (Triage)

## Aim
This week was about static malware analysis: examining a file to work out what it is and whether it's dangerous, without ever running it. Running an unknown file could infect the machine, so analysts start by reading the file's bytes instead. I practised the full triage workflow (hashing, string extraction, PE header inspection, a suspicious-import check, and YARA-style rule matching) on Procmon.exe, a safe, signed Microsoft Sysinternals tool, so I could learn the process on something harmless.

## Safety
Procmon is a legitimate Microsoft tool. Nothing in this lab runs it. Static analysis only reads the file's bytes, so the whole workflow is safe even if the file had been real malware.

## What I Did
Everything is in [`Week08_Static_Malware_Analysis.ipynb`](Week08_Static_Malware_Analysis.ipynb), with the output saved under each cell.

| Section | What it does |
|---|---|
| 1. Hashing | Computes MD5, SHA1 and SHA256 of the file as Indicators of Compromise |
| 2. String extraction | Pulls out readable text embedded in the executable |
| 3. PE header inspection | Reads the entry point, image base and imported libraries using pefile, plus my own suspicious-API checker |
| 4. YARA matching | Rule-based detection (I rebuilt the YARA logic in plain Python, see Challenges) |
| 5. Full triage workflow | Combines everything into one report with automatic IOC extraction |

**To run:** `pip install pefile`, download Procmon from the Sysinternals site, put its path in the Setup cell, and Run All.

## Results
Analysing `Procmon.exe` (4,260,144 bytes):

**Hashes:**
```
MD5    : dcf6fa094db38da96926ca0399e80b63
SHA1   : b668c2457efc276ba4e4e42ea6b7e17de335678a
SHA256 : 92725ab527576eca667bd9284004a516f32fa6ac6550376b91bb7a54efbe0df8
```
SHA256 is the one I'd actually use, because MD5 and SHA1 have known collision weaknesses. I could paste this SHA256 into VirusTotal to confirm it's the genuine Microsoft file.

**Strings:** 26,852 readable strings were found. The first ones are the standard PE markers like `!This program cannot be run in DOS mode.` and section names (`.text`, `.rdata`, `.rsrc`), which is exactly what a normal Windows executable looks like.

**PE headers:** entry point `0xaaa30`, image base `0x400000`. The imports are telling: Procmon imports `WS2_32.dll` (Windows Sockets, i.e. networking) and `FLTLIB.DLL` (the filesystem filter driver library). Both make sense for a tool that monitors system and network activity, and it's a good example of how the import table hints at what a program can do.

**Suspicious-import check (my own addition):** my watch-list flagged `LoadLibraryA` and `GetProcAddress`. These turned out to be false positives, because almost every Windows program uses them, but it's a useful result: it shows the watch-list is a starting point for investigation, not proof of anything. The genuinely alarming combination (`CreateRemoteThread` + `VirtualAllocEx` + `WriteProcessMemory`, which together signal process injection) was not present.

**YARA matching:** the simple "contains http" rule matched, and my stricter "2 of these indicators" rule also matched (on `http` and `.exe`). A single common string like "http" causing a match shows exactly why real rules require several indicators together.

**IOC extraction:** 17 URLs were found, and they're all Microsoft certificate and CRL URLs (e.g. `http://crl.microsoft.com/...`), which is normal for a signed Microsoft binary. The two "IP addresses" it found (`2.0.0.0` and `6.0.0.0`) aren't real IPs at all, just numbers in the file that happen to match the pattern. That's a good reminder that automated IOC extraction always needs a human to sanity-check it.

## Challenges & Fixes
The `yara-python` library wouldn't install. It failed with:

```
error: Microsoft Visual C++ 14.0 or greater is required
...
Failed to build installable wheels for ... yara-python
```

Unlike `pefile`, which is pure Python, `yara-python` is partly written in C and has to be compiled when you install it, which needs Microsoft's C++ Build Tools. I didn't have those, and installing them is a very large download. Rather than get stuck, I thought about what a YARA rule actually is: a set of named string patterns plus a condition like "at least 2 of them must appear". That logic is simple, so I rewrote it in plain Python (the `yara_like_match` function). It produces the same match / no-match result a real YARA rule would, and writing it myself made me understand YARA better than just calling the library would have. I kept the equivalent real YARA rule in the notebook as a comment so it's clear what my code mirrors.

I also hit a smaller issue with the file path: pasting it with "Copy as path" gave me double quotes (`r""C:\...""`), which Python rejected. Removing the extra pair fixed it.

## Reflection
The main thing I took from this week is that static analysis is about triage, not certainty. It's fast and completely safe because the file never runs, which is why it's the first thing an analyst does. In a few seconds I got a fingerprint to look up, a list of readable strings, the libraries the program uses, and a rule-based verdict, all with no risk of infecting anything.

But every single step has a limit, and malware authors target each one on purpose. My own results showed this from both directions. The suspicious-import check produced false positives (flagging `LoadLibraryA` and `GetProcAddress`, which are harmless here), and the IOC extractor produced false positives too (`2.0.0.0` isn't really an IP). At the same time, each technique can produce false negatives: strings can be encrypted so nothing readable appears, the import table can be hidden by resolving functions at runtime with `GetProcAddress`, and YARA only catches patterns someone already wrote a rule for. Hashes are the clearest example of a limit: they're a perfect fingerprint, but the avalanche effect means changing one byte gives a completely new hash, so malware that alters itself slightly each time it spreads (polymorphic malware, which I met in Week 4) defeats hash matching entirely.

That's why static analysis is only the first stage. When it isn't enough, analysts move to dynamic analysis: running the file in an isolated sandbox and watching what it actually does, which is much harder to fake because the malware has to reveal its real behaviour to function. This connects straight back to Week 4, where signature-based detection missed an obfuscated file and the answer was behavioural detection. The strongest approach layers static triage, dynamic analysis and behavioural monitoring so that what one method misses, another catches. Doing the analysis by hand this week, and seeing it produce both false positives and clean results on a file I knew was safe, made it much clearer why no single tool is ever trusted on its own.
