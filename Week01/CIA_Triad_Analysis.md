# Week 1 – CIA Triad Case Study Analysis

For each incident I identify the **primary** CIA principle that was violated, justify that choice, and note any **secondary** impacts.

- **Confidentiality** – only authorised people can access or disclose information
- **Integrity** – information and systems are protected from improper modification
- **Availability** – information and services are reliably accessible when needed

## Summary

| Incident | Primary | Secondary | Attack type |
|---|---|---|---|
| A. Equifax (2017) | **Confidentiality** | Integrity (trust in records) | Passive (data theft) |
| B. Stuxnet (2010) | **Integrity** | Availability | Active |
| C. Dyn DDoS (2016) | **Availability** | – | Active |
| D. Colonial Pipeline (2021) | **Availability** | Confidentiality | Active |
| E. MOVEit (2023) | **Confidentiality** | Integrity (software) | Passive outcome, active entry |
| F. SolarWinds (2020) | **Integrity** | Confidentiality | Active entry, passive espionage |

---

## A. Equifax Data Breach (2017)
**Primary: Confidentiality.** Attackers exploited an unpatched Apache Struts web vulnerability and copied names, Social Security numbers, birth dates and addresses for around 147 million people. Nothing was destroyed and the service stayed online; the harm came entirely from information being disclosed to unauthorised people.

**Secondary:** The data itself wasn't altered, but the stolen identities can be used for fraud for years, which damages the integrity of credit records held elsewhere.

**Lesson:** A known vulnerability with a patch available for months was the entry point. Patch management is a basic control, not an optional extra.

## B. Stuxnet (discovered 2010)
**Primary: Integrity.** Stuxnet changed the instructions sent to the PLCs controlling centrifuge speed, while replaying normal sensor readings to the operators. The system was doing the wrong thing while reporting that everything was fine. That is unauthorised modification of both the process and the data operators relied on.

**Secondary: Availability.** Damaged centrifuges had to be replaced, which reduced enrichment capacity.

**Lesson:** The target network was air-gapped, but the worm reportedly arrived on USB drives. Physical isolation alone isn't a complete defence.

## C. Dyn DNS DDoS (2016)
**Primary: Availability.** The Mirai botnet of compromised IoT devices (cameras, routers using default passwords) flooded Dyn's DNS servers. Twitter, Spotify and Reddit were never breached, but users couldn't resolve their domain names, so the sites were unreachable.

**Secondary:** None significant. No data was stolen or altered.

**Lesson:** Insecure consumer devices became attack infrastructure, and one DNS provider was a single point of failure for many major sites. Redundancy, such as using several DNS providers, reduces this risk.

## D. Colonial Pipeline Ransomware (2021)
**Primary: Availability.** DarkSide ransomware encrypted Colonial's IT systems, and the company shut down pipeline operations as a precaution, causing fuel shortages along the US East Coast.

**Secondary: Confidentiality.** DarkSide also stole around 100 GB of data before encrypting, a "double extortion" tactic. Entry was reportedly through a compromised VPN password on an account without multi-factor authentication.

**Lesson:** The operational technology running the pipeline was not directly encrypted. The shutdown happened because the IT and OT systems weren't separated well enough to keep running safely. One missing MFA control led to a national supply disruption.

## E. MOVEit Supply Chain Attack (2023)
**Primary: Confidentiality.** The Cl0p group used a SQL injection zero-day in MOVEit Transfer to steal data from thousands of organisations, including staff payroll data at BBC and British Airways via their payroll provider. Cl0p skipped encryption and simply stole data and threatened to leak it.

**Secondary: Integrity.** The attackers installed a web shell (LEMURLOOT) on vulnerable servers, so the software itself was modified.

**Lesson:** Victims were affected through a vendor, often one step further removed through a payroll provider. An organisation's attack surface includes the software and suppliers it depends on.

## F. SolarWinds Supply Chain Attack (2020)
**Primary: Integrity.** Attackers compromised the build process for SolarWinds Orion and inserted the SUNBURST backdoor into legitimately signed updates. Customers trusted the code because it was signed, so the integrity of the software supply chain was what failed.

**Secondary: Confidentiality.** The goal was espionage. Around 18,000 organisations installed the update, and a much smaller set of high-value targets (including US government agencies) were then accessed to read email and steal data.

**Lesson:** A digital signature proves who built the code, not that the code is safe. If the build pipeline is compromised, signing just makes malicious code look trustworthy.

---

## Reflection
Picking a single "primary" principle was harder than it looked. Most modern attacks hit more than one part of the triad, and the classification depends on the attacker's goal versus the method used. SolarWinds is a good example: the method was an integrity attack, but the purpose was confidentiality. I classified by the most significant violation the incident relied on, and listed the rest as secondary.

Two patterns stood out. First, **supply chain attacks (E, F) bypass the victim's own defences** by abusing trust in a vendor, which the traditional CIA view of a single system doesn't capture well. Second, many of these incidents started with basic failures (an unpatched server, default IoT passwords, a VPN account without MFA) rather than advanced techniques. That suggests basic controls give the biggest security improvement.

This also links to passive and active attacks. Equifax and MOVEit were mainly about data theft, which is a passive outcome, although getting in required active exploitation. Stuxnet, Dyn and Colonial were active attacks that disrupted or changed systems. Passive attacks are harder to detect because nothing visibly breaks, which helps explain why the Equifax and SolarWinds intrusions went unnoticed for months.
