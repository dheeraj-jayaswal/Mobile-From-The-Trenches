# UI & Local Data Leakage: Clipboard, Keyboard, Screenshots & Task Snapshots (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Sensitive data leaking through the UI layer at runtime · **MASVS:** MASVS-STORAGE, MASVS-PRIVACY · **Mobile Top 10 (2024):** M9 Insecure Data Storage, M6 Inadequate Privacy Controls *(FACT: verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Data from local system / clipboard / screen capture *(technique by name; confirm `Txxxx` ID — FACT: Unverified for the specific ID)*
>
> **Severity:** Low → Medium (higher on shared/compromised devices) — this is the "data you encrypted at rest leaks anyway" surface: through the clipboard, keyboard caches, the app-switcher snapshot, and screenshots.
>
> **Real-world impact:** An app can get storage, crypto, and TLS perfect and still spill secrets through the UI. The general pasteboard is readable by other apps; third-party keyboards see what's typed; the OS screenshots the app when backgrounded (shown in the task switcher and cached to disk); and screenshots/screen-recording capture whatever is on screen. These are the leaks defenders forget and testers find quickly.

---

## 🧭 How To Read This Page

**Fundamentals → The Leak Surface Map → Phase 1 (enumerate) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Hands-On → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** data is safe at rest *and* in transit, but the **UI layer** is a third state most apps ignore. Anything shown, typed, copied, or snapshotted can leave the app's trust boundary through OS-mediated channels.

**Why this surface is productive:** these leaks need no exploit — they're default behaviors you have to *opt out* of. Copy a token to the clipboard and any app can read it; let the default keyboard learn a PAN; let the OS snapshot a screen showing a balance; allow screenshots of a secret. Each is a one-line fix the app simply didn't make.

**Glossary:**

```
General pasteboard   Cross-app clipboard; other apps (and, historically, other devices) can read it.
Task/app snapshot    OS captures the top screen when the app backgrounds (app switcher + on-disk cache).
FLAG_SECURE (Android) Marks a window non-screenshot/non-recordable and blank in the snapshot.
isSecureTextEntry/   iOS secure field (masks + limits snapshot/keyboard caching).
Keyboard cache       Predictive/learned text; 3rd-party keyboards can exfiltrate keystrokes.
Autofill/accessibility Can expose field contents to other components.
```

---

## 📖 The Leak Surface Map (the catalogue)

- **Clipboard** — app copies a token/OTP/PAN to the general pasteboard; another app reads it; pasteboard persists and (historically) syncs across devices.
- **Task-switcher snapshot** — sensitive screen captured when backgrounded, visible in the recents view and cached unencrypted to disk.
- **Screenshots / screen recording** — user or malware captures a screen with secrets; no `FLAG_SECURE` / no screenshot suppression.
- **Keyboard** — third-party IME sees keystrokes; predictive text learns secrets; secure-entry not set on sensitive fields.
- **Autofill / a11y exposure** — field contents exposed to autofill or accessibility tree beyond what's intended.

---

## 🔍 Phase 1 — Enumerate The Surface

- Identify screens showing secrets (tokens, balances, PANs, OTPs, recovery phrases) and sensitive input fields.
- Check for `FLAG_SECURE` on sensitive Android windows; `isSecureTextEntry` on iOS fields; screenshot/recording suppression.
- Check what the app copies to the clipboard and whether it sets an expiry / marks it sensitive.
- Note whether sensitive fields allow third-party keyboards and whether predictive text is disabled.

---

## 🧪 Phase 2 — Proving It Safely

On **your own** throwaway app + test device:

```bash
# Android — read the clipboard after the app copies a secret (co-app model)
adb shell service call clipboard 2   # or a trivial throwaway app that reads the primary clip
# Trigger the task snapshot: show a secret screen, press Home, inspect the recents thumbnail;
# pull the snapshot cache (device/version dependent path) and confirm the secret is visible.
# Screenshot a secret screen; confirm no FLAG_SECURE blocked it.
```

iOS: background the app on a secret screen and inspect the snapshot in the app switcher; confirm whether the screen is blanked. Record exactly what leaked. **EVIDENCE: VERIFIED** when the secret is recovered outside the app.

---

## 💥 Phase 3 — Impact & Chains

- Clipboard OTP/token read by a malicious app → session/account compromise (chain into [`Mobile-to-API-to-Cloud-Chains.md`](Mobile-to-API-to-Cloud-Chains.md)).
- Task snapshot of a balance/recovery screen cached to disk → recoverable by a device-holder or backup (chain into [`Insecure-Data-Storage.md`](Insecure-Data-Storage.md) / backup exposure).
- Keystroke capture via a malicious IME → credential theft. Individually Low–Medium; in a chain, materially higher — grade accordingly.

---

## 🌍 Real-World Incidents

Clipboard-read behavior prompted OS-level changes (paste notifications; cross-device clipboard scrutiny), and task-snapshot caching of sensitive screens is a recurring finding in banking-app assessments. *(FACT: Likely as a class; cite specific advisories/OS release notes in a deliverable — don't assert a version behavior from memory.)*

---

## 🧰 Tooling & Automation

`adb` (clipboard, snapshot cache, screenshot), MobSF (flags missing `FLAG_SECURE`/secure-entry), Frida (hook clipboard/keyboard APIs), manual backgrounding tests. *(FACT: snapshot cache paths and clipboard APIs are version-gated — confirm per target.)*

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

For **clipboard token read by a co-installed app**:

- AV:L, AC:L, AT:P (app must copy the secret during normal use), PR:N, UI:N (for the reader), VC:H (token), VI/VA per what the token unlocks.
- **Reasoning:** local channel, realistic co-app attacker; confidentiality-driven. On its own Low–Medium; the swing is what the token grants — score the realized outcome, not the clipboard read in isolation. *(FACT: confirm required CVSS version; v4.0 current.)*

---

## 🛡️ Remediation

- Don't put secrets on the general clipboard. If you must, mark it sensitive (Android 13+ `ClipDescription` sensitive flag / `EXTRA_IS_SENSITIVE`) and set an expiry; prefer no-copy flows (tap-to-fill).
- Set `FLAG_SECURE` on sensitive Android windows; blank/placeholder the iOS snapshot on `applicationWillResignActive`.
- Use secure text entry (`isSecureTextEntry`) and disable predictive text/caching on sensitive fields; consider restricting third-party keyboards for high-sensitivity input.
- Exclude sensitive views from autofill/accessibility where inappropriate; mask on-screen secrets by default (reveal on demand).

---

## 📡 Detection & Logging (defender's view)

Client-side telemetry here is limited (these are OS behaviors). Prefer design-time controls; where available, log secure-field usage and flag builds missing `FLAG_SECURE`/secure-entry in CI (MobSF gate). Server-side, short-lived tokens limit clipboard/snapshot blast radius.

---

## 🧩 Platform Notes

- **Android:** `FLAG_SECURE` blanks screenshots, screen recording, and the snapshot; clipboard sensitivity flags and paste notifications are version-gated. *(FACT: confirm per `targetSdk`.)*
- **iOS:** snapshot blanking is a manual step on backgrounding; `isSecureTextEntry` limits caching/snapshot of a field; general pasteboard is readable (use `UIPasteboard` expiry/`localOnly` where supported).

---

## 🧪 Build-a-Lab

A throwaway app with a "show token" screen and a "copy token" button, plus a sensitive input field. Demonstrate: clipboard read from a second app, a cached task snapshot showing the token, and a screenshot of the secret. Then add `FLAG_SECURE`/snapshot blanking, secure entry, and a no-copy flow, and confirm each leak is closed.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/ui-data-leakage/`](labs/ui-data-leakage/)** — an evaluator over UI/clipboard/snapshot events flags a copied secret, an unblanked snapshot, and a screenshot-able secret screen; fixed = sensitive-clipboard + expiry, `FLAG_SECURE`/snapshot blanking, secure entry. Dummy `CANARY-7F3A`, non-weaponized.

> Your own throwaway app + test device only. The offline lab models the UI-leak decisions; the README gives the real `adb`/backgrounding proof steps.

---

## ✅ Tester's Checklist

```
[ ] Listed screens/fields showing or accepting secrets
[ ] Tested clipboard read by a second app after a copy
[ ] Captured the task-switcher snapshot of a sensitive screen (+ on-disk cache)
[ ] Screenshotted a secret screen (FLAG_SECURE missing?)
[ ] Checked secure text entry + predictive-text/3rd-party-keyboard exposure
[ ] Graded EVIDENCE; scored CVSS v4.0 on the realized outcome; graded chains
[ ] Mapped to MASVS-STORAGE / MASVS-PRIVACY and (verified) Mobile Top 10 category
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — clipboard read, task-snapshot caching, screenshot leakage, and keyboard capture are well-documented classes; cite the specific advisory/OS note in a deliverable.
- **FACT: Verify per target** — snapshot cache paths, clipboard sensitivity flags, and secure-entry effects are version-gated; confirm against the target OS.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — VERIFIED when the secret is recovered outside the app; severity swings on what the secret unlocks.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-STORAGE, MASVS-PRIVACY (mas.owasp.org).
- OWASP MASTG v2.0.0 — clipboard / screenshot / keyboard / backgrounding test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M9 Insecure Data Storage, M6 Inadequate Privacy Controls.
- Android Developers — `FLAG_SECURE`, clipboard sensitivity flags, autofill.
- Apple — snapshot handling on backgrounding, `isSecureTextEntry`, `UIPasteboard`.
- MITRE ATT&CK for Mobile — data from local system / clipboard / screen capture (map technique ID).
