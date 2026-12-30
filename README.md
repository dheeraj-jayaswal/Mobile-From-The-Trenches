<div align="center">

# 📱 Mobile From The Trenches
### Offensive Security Field Notes — iOS, Android & Hybrid Apps

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Dheeraj%20Kumar%20Jayaswal-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/dheerajkumarjayaswal)
[![Location](https://img.shields.io/badge/Location-Dublin%2C%20Ireland-FF6B6B?style=for-the-badge&logo=googlemaps&logoColor=white)](https://github.com/dheeraj-jayaswal)
[![Experience](https://img.shields.io/badge/Experience-16%2B%20Years%20IT-2ECC71?style=for-the-badge)](https://linkedin.com/in/dheerajkumarjayaswal)
[![Focus](https://img.shields.io/badge/Focus-Mobile%20%7C%20iOS%20%7C%20Android%20Security-6f42c1?style=for-the-badge)](https://github.com/dheeraj-jayaswal)

</div>

---

## 📌 What This Repository Actually Is

This repo is my **practical offensive-security reference for mobile applications** — how I actually test iOS, Android, and hybrid/cross-platform apps on authorized engagements. Same lens as the rest of my work: understand *why* the platform behaves the way it does (and what its defaults really are), then find where the app, the device, or the backend behind it gets compromised.

The organising idea is that **the device is a hostile client**: anything the app enforces on-device can be observed and overridden by someone who controls the device. So this repo is organised by **attack surface** and mapped to the frameworks that actually fit mobile:

- **OWASP MASVS 2.1.0** — the control standard (8 groups: STORAGE, CRYPTO, AUTH, NETWORK, PLATFORM, CODE, RESILIENCE, PRIVACY); verification levels (L1/L2/R) now live as **MASTG profiles**.
- **OWASP MASTG v2.0.0** — the modular "atomic test" testing guide (the former MSTG), and **MASWE v1.0.0** — the weakness layer linking tests ↔ controls.
- **OWASP Mobile Top 10 (2024)** — the awareness list (first refresh since 2016).
- **MITRE ATT&CK for Mobile** — adversary techniques (referenced by name; IDs confirmed per engagement).

> **Scope & ethics:** Everything here is for **authorized testing on apps and devices you own or have explicit written permission to assess**. Mobile reversing, instrumentation, and pinning-bypass against software you don't own may breach app terms, platform policy, or local law — test your own builds, root/jailbreak only test devices, and stay inside the ROE.

---

## 🧭 How This Fits With My Other Repos

| Repository | What's in it |
|---|---|
| **[Mobile-From-The-Trenches](https://github.com/dheeraj-jayaswal/Mobile-From-The-Trenches)** *(this repo)* | Offensive testing of iOS/Android/hybrid apps — mapped to OWASP MASVS 2.1.0, MASTG v2, MASWE, Mobile Top 10 2024, MITRE ATT&CK Mobile |
| [AI-LLM-From-The-Trenches](https://github.com/dheeraj-jayaswal/AI-LLM-From-The-Trenches) | Offensive testing of LLM, RAG & agentic systems — OWASP LLM 2026, Agentic ASI 2026, MITRE ATLAS |
| [Cloud-From-The-Trenches](https://github.com/dheeraj-jayaswal/Cloud-From-The-Trenches) | Offensive testing of AWS/Azure/GCP + containers/Kubernetes — MITRE ATT&CK Cloud, CIS Benchmarks, CSA CCM |
| [AppSec-From-The-Trenches](https://github.com/dheeraj-jayaswal/AppSec-From-The-Trenches) | Pentest tools & web methodology reference |
| [API-From-The-Trenches](https://github.com/dheeraj-jayaswal/API-From-The-Trenches) | Deep-dive API security — OWASP API Top 10, BOLA, JWT, GraphQL |
| [From-Dev-To-Attacker](https://github.com/dheeraj-jayaswal/From-Dev-To-Attacker) | Vulnerability field journal from a developer's lens |
| [Bug-Bounty-Hunting-Companion](https://github.com/dheeraj-jayaswal/Bug-Bounty-Hunting-Companion) | Disclosed bug bounty reports as reproducible checklists |
| [CICD-Goat-Vapt-Writeup](https://github.com/dheeraj-jayaswal/CICD-Goat-Vapt-Writeup) | Full VAPT writeup against OWASP CICD-Goat |
| [Pentest-Engagement-Playbook](https://github.com/dheeraj-jayaswal/Pentest-Engagement-Playbook) | Scoping, ROE, severity rationale, reporting templates |
| [From-Pentester-To-Red-Teamer](https://github.com/dheeraj-jayaswal/From-Pentester-To-Red-Teamer) | Roadmap for moving from Web/API into Red Teaming |
| [DarkWeb-From-The-Trenches](https://github.com/dheeraj-jayaswal/DarkWeb-From-The-Trenches) | Threat intelligence & dark web OSINT methodology |
| [.pcap-Arsenal](https://github.com/dheeraj-jayaswal/.pcap-Arsenal) | Packet captures organized by protocol |
| [From-Zero-To-CVE](https://github.com/dheeraj-jayaswal/From-Zero-To-CVE) | My end-to-end playbook for taking a vulnerability from discovery to a published CVE with verified credit — CNA routing, responsible disclosure, GHSA/VulDB/MITRE CNA-LR submission walkthroughs, honest FACT/EVIDENCE grading, and copy-paste templates |

---

## 🗂️ Index — Attack-Surface Pages

Each page is a self-contained field note: fundamentals → enumerate → prove safely → impact & chains → real-world incidents → tooling → a CVSS v4.0 assessment with reasoning → remediation → detection → build-a-lab → checklist.

### Data & Transport

| Topic | Page |
|---|---|
| Insecure data storage (Keychain / Keystore / prefs / SQLite / backups) | [Insecure-Data-Storage.md](Insecure-Data-Storage.md) |
| Insecure communication & TLS / certificate-pinning bypass | [Insecure-Communication-and-Pinning-Bypass.md](Insecure-Communication-and-Pinning-Bypass.md) |

### Platform & Identity

| Topic | Page |
|---|---|
| Platform interaction & IPC (intents, exported components, deep/universal links, URL schemes, pasteboard) | [Platform-Interaction-and-IPC.md](Platform-Interaction-and-IPC.md) |
| Authentication, authorization & biometrics (local-auth bypass, session, OAuth-on-mobile) | [Authentication-Authorization-and-Biometrics.md](Authentication-Authorization-and-Biometrics.md) |

### Code & Runtime

| Topic | Page |
|---|---|
| Reverse engineering & binary protections (static analysis, anti-tamper, obfuscation) | [Reverse-Engineering-and-Binary-Protections.md](Reverse-Engineering-and-Binary-Protections.md) |
| Runtime instrumentation & root/jailbreak-detection bypass (Frida / Objection) | [Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md](Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md) |

### Cryptography & Hybrid

| Topic | Page |
|---|---|
| Cryptography misuse | [Cryptography-Misuse.md](Cryptography-Misuse.md) |
| WebViews & hybrid apps (React Native / Flutter / Cordova / Capacitor, JS bridges) | [WebViews-and-Hybrid-Apps.md](WebViews-and-Hybrid-Apps.md) |

### Supply Chain, Privacy & Chains

| Topic | Page |
|---|---|
| Secrets & mobile supply chain (hardcoded keys, SDKs, third-party libs) | [Secrets-and-Mobile-Supply-Chain.md](Secrets-and-Mobile-Supply-Chain.md) |
| Privacy, permissions & data collection | [Privacy-Permissions-and-Data-Collection.md](Privacy-Permissions-and-Data-Collection.md) |
| Mobile → API → cloud chains (BOLA/BFLA through the app) | [Mobile-to-API-to-Cloud-Chains.md](Mobile-to-API-to-Cloud-Chains.md) |

---

## 📚 Frameworks & Standards Referenced

Every identifier is labeled for confidence, the same convention I use in all my work: **FACT: Verified** (confirmed against a primary source), **FACT: Likely** (strong secondary corroboration), **FACT: Unverified**.

| Framework | Edition used | Confidence |
|---|---|---|
| OWASP MASVS | **2.1.0** (Jan 2024) — 8 control groups incl. MASVS-PRIVACY; levels moved to MASTG profiles | FACT: Verified — re-confirm at `mas.owasp.org` |
| OWASP MASTG | **v2.0.0** (Jun 2026) — modular "atomic test" refactor of the former MSTG | FACT: Verified — re-confirm at `mas.owasp.org` |
| OWASP MASWE | **v1.0.0** (2026) — weakness layer linking MASTG tests ↔ MASVS controls | FACT: Verified |
| OWASP Mobile Top 10 | **2024** final release (M1 Improper Credential Usage … ) — first refresh since 2016 | FACT: Likely — confirm exact M-numbering per engagement |
| MITRE ATT&CK for Mobile | Current matrix — techniques referenced by name; `Txxxx` IDs confirmed per engagement | FACT: Likely |
| OWASP ASVS | **5.0.0** (May 2025) — for the backend/API the app talks to | FACT: Likely |

> **Note on currency:** mobile platform behaviour changes fast and silently — e.g. Android ignoring user-added CAs by default since API 24, the account-level iOS/Android storage and backup defaults, and the **`androidx.security:security-crypto` (JetSec Crypto) deprecation (Apr 2025, v1.1.0-alpha07)**. Always confirm the *current* platform behaviour and the *app's actual* configuration; never assume a default is in force.

---

## 🧪 How I Test (Methodology Shape)

1. **Treat the device as hostile** — assume root/jailbreak, instrumentation, and a malicious co-installed app. Anything the app enforces on-device is bypassable; the real boundary is the server.
2. **Map every input and sink** — exported components, deep links, IPC, WebView bridges, stored data, and the backend API the app drives. Mark where attacker-influenceable input reaches a sensitive sink.
3. **Prove safely & reversibly** — a canary string, a test account, your own proof app, a read-only call. Don't exfiltrate real user data to prove at-rest or authz exposure.
4. **Chain across surfaces** — the high-impact findings cross boundaries: stored token → API replay → account takeover; deep link → backend IDOR; mobile → API → cloud.
5. **Grade honestly** — each finding carries **EVIDENCE: VERIFIED / STRONG SIGNAL / WEAK SIGNAL / THEORETICAL**, kept separate from the **FACT** confidence on any framework/CVE/CVSS/default claim.

---

## 👤 About Me

- 👤 **Name** — Dheeraj Kumar Jayaswal
- 🌍 **Location** — Dublin, County Dublin, Ireland
- 💼 **Role** — Principal Penetration Testing Consultant | VikingCloud (previously Technology Lead – Offensive Security, Infosys Limited)
- 🎯 **Primary Focus** — Web Application, API, Cloud & AI/LLM Security — Offensive Security Consulting
- 🔎 **Edge** — Started as a full-stack developer (ASP.NET / SQL Server) — I think like a developer and attack like a hacker
- 🎓 **Pursuing** — OSCP (OffSec) · OSED (OffSec) → OSCE3
- 🏢 **Domains** — Income Tax · Banking · Retail · E-commerce · Freight Logistics · Education
- 📝 **Sharing** — Enterprise pentest field notes, methodology, and practical write-ups from real-world engagements

---

## 🏅 Certifications

| Certification | Issuer | Status |
|---|---|---|
| Certified Ethical Hacker (CEH) | EC-Council | ✅ 2021 |
| AWS Certified Solutions Architect – Associate | Amazon Web Services | ✅ 2022 |
| AWS Certified Cloud Practitioner | Amazon Web Services | ✅ 2022 |
| Executive Certificate in Cyber Security | IIT Kanpur | ✅ 2026 |
| OSWE — OffSec Web Expert (OSCE3 track) | OffSec | ✅ 2026 |
| OSEP — OffSec Experienced Penetration Tester | OffSec | ✅ 2026 |
| CRTP — Certified Red Team Professional | Altered Security | ✅ 2026 |
| CRTL — Certified Red Team Lead | Zero-Point Security (Fortra) | ✅ 2026 |
| CRTO — Certified Red Team Operator | Zero-Point Security (Fortra) | ✅ 2026 |

**Future direction — Red Teaming:** OSCP · OSED · CRTE (→ OSCE3)

---

## 📄 License

[![License](https://img.shields.io/badge/license-CC%20BY%204.0-blue)](LICENSE.md)
[![Last Commit](https://img.shields.io/github/last-commit/dheeraj-jayaswal/Mobile-From-The-Trenches)](https://github.com/dheeraj-jayaswal/Mobile-From-The-Trenches/commits/main)

Written content licensed under CC BY 4.0 — see [LICENSE.md](LICENSE.md). Platform, product, and tool names belong to their respective owners.

⭐ If this helped you, consider starring the repo — it helps others find it too.

---

## 🤝 Connect

[LinkedIn](https://linkedin.com/in/dheerajkumarjayaswal) — open to consulting, collaboration, and security discussions.

---

## 🔗 References

- [OWASP Mobile Application Security (MAS)](https://mas.owasp.org/) — MASVS, MASTG & MASWE
- [OWASP Mobile Top 10](https://owasp.org/www-project-mobile-top-10/)
- [MITRE ATT&CK for Mobile](https://attack.mitre.org/matrices/mobile/)
- Android & Apple platform security documentation (confirm current behaviour)

---

<div align="center">

*On mobile, the client is hostile — everything the app enforces on the device is just a speed bump.*

**#MobileSecurity · #iOS · #Android · #MASVS · #MASTG · #RedTeam · #OffensiveSecurity**

</div>
