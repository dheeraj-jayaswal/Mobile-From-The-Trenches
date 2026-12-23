<div align="center">

# 📱 Mobile-From-The-Trenches

### iOS · Android · Hybrid — mobile application security from first principles to depth

*Field notes from authorized mobile engagements — not a cheat-sheet, a way of thinking about the device as an attack surface.*

![Focus](https://img.shields.io/badge/Focus-Mobile%20AppSec-2d6cdf)
![Platforms](https://img.shields.io/badge/Platforms-iOS%20%7C%20Android%20%7C%20Hybrid-6f42c1)
![Standards](https://img.shields.io/badge/Mapped%20to-MASVS%202.1.0%20%7C%20MASTG%20v2%20%7C%20Mobile%20Top%2010%202024-0a7)
![Scope](https://img.shields.io/badge/Use-Authorized%20Testing%20Only-c0392b)

</div>

---

## What This Repository Actually Is

A working offensive-security engineer's notes on **attacking mobile applications** — iOS, Android, and hybrid/cross-platform — built the way I actually assess them: from the fundamentals of *why* a surface exists, through *how* to find and prove a flaw safely, to the *impact and chains* that make it matter in a report.

Every page follows the same spine: **start at the beginning** (what the surface is, a glossary), move through a **taxonomy**, then **Phase 1 → find/enumerate**, **Phase 2 → prove safely**, **Phase 3 → impact & chains**, with **real-world incidents, tooling, a reasoned CVSS v4.0 example, remediation, detection, platform notes, a build-a-lab, a tester's checklist, and a FACT summary**.

This is deliberately **not** a copy-paste payload dump. Mobile findings live or die on *device context* — what the OS gives you for free, what the app opted into, what runs client-side that should have been server-side. The notes teach that context so a finding holds up under review.

> ⚠️ **Scope & ethics.** Everything here assumes an **authorized engagement with defined scope** and apps/devices you own or are contracted to test. Mobile reversing, instrumentation, and pinning-bypass against software you don't own may breach the app's terms, local law, or both. Test your own builds or stay inside the ROE.

---

## How This Fits With My Other Repos

| Repo | What it covers | Mobile tie-in |
|---|---|---|
| **Mobile-From-The-Trenches** *(this repo)* | iOS / Android / hybrid app security | — |
| **AI-LLM-From-The-Trenches** | LLM & agentic (ASI) security | Mobile apps increasingly ship on-device/LLM-backed features — prompt injection reaches the mobile client |
| **Cloud-From-The-Trenches** | Cloud attack surfaces & chains | The mobile app's backend is usually cloud; mobile → API → cloud is a live chain |
| *(AppSec / API / Pentest / Red-Team repos)* | Web/API, network, AD, engagement playbooks | Mobile talks to the same APIs — BOLA/BFLA reached through the app |

*(Cross-repo "How This Fits" tables are synced across all repos once the current build-out is complete.)*

---

## 🗺️ Attack-Surface Index

| # | Surface | Page |
|---|---|---|
| 1 | Insecure data storage (Keychain / Keystore / prefs / SQLite / backups) | [Insecure-Data-Storage.md](Insecure-Data-Storage.md) |
| 2 | Insecure communication & TLS / certificate-pinning bypass | [Insecure-Communication-and-Pinning-Bypass.md](Insecure-Communication-and-Pinning-Bypass.md) |
| 3 | Platform interaction & IPC (intents, exported components, deep/universal links, URL schemes, pasteboard) | [Platform-Interaction-and-IPC.md](Platform-Interaction-and-IPC.md) |
| 4 | Authentication, authorization & biometrics (local auth bypass, session, OAuth-on-mobile) | [Authentication-Authorization-and-Biometrics.md](Authentication-Authorization-and-Biometrics.md) |
| 5 | Reverse engineering & binary protections (static analysis, anti-tamper, obfuscation) | *(planned)* |
| 6 | Runtime instrumentation & root/jailbreak-detection bypass (Frida / Objection) | *(planned)* |
| 7 | Cryptography misuse | *(planned)* |
| 8 | WebViews & hybrid apps (React Native / Flutter / Cordova / Capacitor, JS bridges) | *(planned)* |
| 9 | Secrets & mobile supply chain (hardcoded keys, SDKs, third-party libs) | *(planned)* |
| 10 | Privacy, permissions & data collection | *(planned)* |
| 11 | Mobile → API → cloud chains (BOLA/BFLA through the app) | *(planned)* |

*(Index fills in as batches land, same as the AI-LLM and Cloud repos.)*

---

## 📐 Standards This Repo Maps To

Confirmed against primary sources; I score and cite in the edition a program/client requires and say which.

- **OWASP MASVS 2.1.0** (Jan 2024) — 8 control groups (STORAGE, CRYPTO, AUTH, NETWORK, PLATFORM, CODE, RESILIENCE, PRIVACY). Verification levels (L1/L2/R) now live as **MASTG profiles**, not in MASVS itself.
- **OWASP MASTG v2.0.0** (June 2026) — the modular, "atomic test" testing guide (the former MSTG).
- **OWASP MASWE v1.0.0** (2026) — weakness layer linking MASTG tests ↔ MASVS controls.
- **OWASP Mobile Top 10 (2024)** — awareness list (M1 Improper Credential Usage … ), first refresh since 2016.
- **MITRE ATT&CK for Mobile** — adversary techniques (mapped by name; technique IDs confirmed per engagement).
- **OWASP ASVS 5.0.0** — for the backend/API the mobile app talks to.

> **FACT discipline (my standing rule):** every CVE, CVSS, CWE, MASVS/MASTG/MASWE ID, OWASP category, and ATT&CK technique ID is labelled **Verified / Likely / Unverified**, and finding evidence is graded **VERIFIED / STRONG SIGNAL / WEAK SIGNAL / THEORETICAL** — the two scales are kept separate. No invented IDs.

---

## 👤 About Me

I'm **Dheeraj Kumar Jayaswal**, an offensive-security consultant working across the full spectrum: web application & API, **mobile (iOS, Android, hybrid)**, network & Active Directory, cloud, CI/CD pipeline security, SAST/SCA/DAST, OT/IoT, hardware, product security, and AI/LLM & agentic-system (ASI) security. I also consult on security across multiple industries and jurisdictions. All engagements are authorized with defined scope.

These repos are where I write down how I actually think about each surface — from first principles to the depth a real assessment needs.

---

## 🎓 Certifications

| Certification | Full name | Earned |
|---|---|---|
| **CEH** | Certified Ethical Hacker | ✅ 2026 |
| **CRTO** | Certified Red Team Operator | ✅ 2026 |
| **CRTP** | Certified Red Team Professional | ✅ 2026 |
| **CRTL** | Certified Red Team Lead | ✅ 2026 |
| **OSWE** | Offensive Security Web Expert | ✅ 2026 |
| **OSEP** | Offensive Security Experienced Penetration Tester | ✅ 2026 |

---

## 📄 License

Content licensed under **[CC BY 4.0](LICENSE.md)** — use it, adapt it, teach from it; just credit the source.

## 🔗 Connect

Findings, corrections, and war stories welcome — open an issue or see **[CONTRIBUTING.md](CONTRIBUTING.md)**. Security-sensitive notes: **[SECURITY.md](SECURITY.md)**.

---

<div align="center">

*Built from real engagements. Authorized testing only.*

`#MobileSecurity` · `#AndroidSecurity` · `#iOSSecurity` · `#MASVS` · `#MASTG` · `#OWASP` · `#Pentesting` · `#RedTeam` · `#AppSec` · `#OffensiveSecurity`

</div>
