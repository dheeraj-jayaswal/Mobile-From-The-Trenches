# Backup & Cloud-Sync Exposure (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Sensitive data leaving the sandbox via backups and cloud sync · **MASVS:** MASVS-STORAGE · **Mobile Top 10 (2024):** M9 Insecure Data Storage, M8 Security Misconfiguration *(FACT: verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Data from local system / backup recovery *(technique by name; confirm `Txxxx` ID — FACT: Unverified for the specific ID)*
>
> **Severity:** Medium — the data is stored correctly *inside* the sandbox, then copied *out* of it by the OS backup/sync machinery into a place the app no longer controls (a local `adb backup`, an iCloud/Google backup, a desktop backup).
>
> **Real-world impact:** An app can nail at-rest encryption and still ship its secrets off-device because `allowBackup` is on, or because a Keychain item has an accessibility class that lets it ride into an unencrypted backup. The attacker model is a device-holder (lost/stolen/evil-maid), a shared computer with a desktop backup, or a compromised cloud backup account. The fix is to mark sensitive data non-backup and bind it to hardware so it can't leave intact.

---

## 🧭 How To Read This Page

**Fundamentals → The Exposure Surface Map → Phase 1 (enumerate) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Hands-On → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** the sandbox is not the only copy. The OS backup and cloud-sync systems can duplicate app data to locations with a *different* (often weaker) trust boundary. "Encrypted at rest in the sandbox" says nothing about the backup copy.

**Why this surface is productive:** backup is on-by-default or easy-to-misconfigure, and developers rarely audit what ends up in a backup. Secrets written to shared prefs, SQLite, or files get swept into the backup set; Keychain/Keystore items leave or stay depending on subtle accessibility flags most teams never check.

**Glossary:**

```
android:allowBackup   If true, app data is included in backups (adb backup / cloud). Default historically true.
Auto Backup (Android) Cloud backup of app data; controlled by allowBackup + backup rules (include/exclude).
fullBackupContent /   XML rules listing what to include/exclude from backup.
  dataExtractionRules  (newer API) include/exclude for cloud + device-transfer.
adb backup            Local backup pull (deprecated/limited on newer OS but still relevant on many targets).
iOS backup            iTunes/Finder + iCloud backup of app container.
Keychain accessibility kSecAttrAccessible... class decides if an item is backed up / migrates to a new device.
  ThisDeviceOnly      Variants that do NOT leave the device in a backup (e.g. ...ThisDeviceOnly).
NSURLIsExcludedFromBackupKey  Marks a file to be skipped by iOS backup.
```

---

## 📖 The Exposure Surface Map (the catalogue)

- **`allowBackup=true`** — the app's data directory is swept into `adb backup`/cloud backup; secrets in prefs/DB/files leave the sandbox.
- **Missing backup rules** — no `fullBackupContent`/`dataExtractionRules` excludes, so even token caches get backed up.
- **iOS files not excluded** — sensitive files in the container without `NSURLIsExcludedFromBackupKey` ride into iCloud/desktop backups.
- **Keychain accessibility too broad** — items without a `...ThisDeviceOnly` class are included in backups / migrate to a new device, carrying credentials off-device.
- **Cloud backup account compromise** — backup set in a weaker-protected cloud account becomes the exfil path.

---

## 🔍 Phase 1 — Enumerate The Surface

- Android: read `android:allowBackup` and any `fullBackupContent`/`dataExtractionRules`; list what the data dir holds (prefs/DB/files) and whether secrets are there.
- iOS: inventory container files and their backup-exclusion flags; enumerate Keychain items and their `kSecAttrAccessible` classes.
- Identify which secrets are durable (long-lived tokens, keys, PII) vs ephemeral — durable + backed-up is the finding.

---

## 🧪 Phase 2 — Proving It Safely

On **your own** throwaway app + test device:

```bash
# Android — pull a local backup and inspect for the planted canary (where supported by the target OS)
adb backup -f lab.ab com.example.lab    # confirm on-device before relying on this; version-gated
# (unpack lab.ab -> tar) then grep for CANARY. If allowBackup=true and no excludes, the secret is there.
grep -r CANARY extracted/
```

iOS: create a Finder/iCloud backup of a test device, inspect the app container copy / Keychain migration on restore to a second test device, and confirm whether the secret came across. **EVIDENCE: VERIFIED** when the secret is recovered from the backup set.

---

## 💥 Phase 3 — Impact & Chains

- Long-lived token recovered from a backup → account access without the device (chain to [`Mobile-to-API-to-Cloud-Chains.md`](Mobile-to-API-to-Cloud-Chains.md)).
- Keychain credential migrating to an attacker-controlled restore → persistent access.
- Combine with [`Insecure-Data-Storage.md`](Insecure-Data-Storage.md): the storage fix (Keystore/Keychain) must also use the right backup/accessibility class or the secret still escapes.

---

## 🌍 Real-World Incidents

`allowBackup` misconfig and `adb backup` extraction are long-standing, widely-documented findings; iOS backups including sensitive container files / Keychain items with overly-broad accessibility recur in assessments. *(FACT: Likely as a class; cite the specific advisory/writeup and the current OS backup behavior in a deliverable.)*

---

## 🧰 Tooling & Automation

`adb backup` + unpack (abe/tar), MobSF (flags `allowBackup`, missing backup rules), iOS backup inspection tooling, Keychain dumpers on a jailbroken **test** device. *(FACT: `adb backup` support and Keychain class behavior are version-gated — confirm per target.)*

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

For **long-lived token recovered from a local backup** (`allowBackup=true`):

- AV:**P** (physical — attacker needs the device or a desktop backup) or AV:L depending on the exact path, AC:L, AT:P, PR:N, UI:N, VC:H, VI/VA per token.
- **Reasoning:** the honest attack vector is usually Physical/Local (you need the device or its backup), not Network — don't inflate to AV:N. Impact is high if the token is long-lived; short-lived tokens shrink the window. Score the realized outcome. *(FACT: confirm required CVSS version; v4.0 current.)*

---

## 🛡️ Remediation

- Android: set `android:allowBackup="false"` for sensitive apps, **or** define `dataExtractionRules`/`fullBackupContent` that **exclude** credential/token stores; never back up a decrypted secret.
- iOS: mark sensitive files `NSURLIsExcludedFromBackupKey`; store secrets in the Keychain with a `...ThisDeviceOnly` accessibility class so they don't ride into backups or migrate.
- Keep secrets in Keystore/Keychain (not prefs/files) **and** verify the backup/accessibility flags — the two fixes are complementary (see the storage lab).
- Prefer short-lived, server-revocable tokens so a recovered backup ages out quickly.

---

## 📡 Detection & Logging (defender's view)

Backup extraction is off-device and largely invisible to the app; rely on design-time controls and CI gates (MobSF flagging `allowBackup`/missing excludes). Server-side: short token lifetimes + revocation and anomaly detection on token reuse from a new device limit blast radius.

---

## 🧩 Platform Notes

- **Android:** `allowBackup` default and `adb backup` capability vary by OS version; `dataExtractionRules` superseded `fullBackupContent` on newer APIs. *(FACT: confirm per `targetSdk`.)*
- **iOS:** backup inclusion is governed by file-exclusion keys and Keychain accessibility classes; `...ThisDeviceOnly` is the key control for non-migrating secrets.

---

## 🧪 Build-a-Lab

A throwaway app that writes a canary token to prefs/a file and a Keychain/Keystore item. Demonstrate the token appearing in an `adb backup` (Android) or an iOS backup/restore to a second test device. Then set `allowBackup=false`/exclusion rules and `...ThisDeviceOnly`, and confirm the secret no longer leaves.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/backup-cloud-sync/`](labs/backup-cloud-sync/)** — a backup-manifest evaluator shows a secret swept into the backup set (allowBackup + no excludes / broad Keychain class); fixed = allowBackup=false / exclusion rules + `...ThisDeviceOnly`. Dummy `CANARY-7F3A`, non-weaponized.

> Your own throwaway app + test device only. The offline lab models the backup-inclusion decision; the README gives the real `adb backup` / iOS backup proof steps.

---

## ✅ Tester's Checklist

```
[ ] Read allowBackup + backup rules (Android); file-exclusion keys (iOS)
[ ] Enumerated Keychain items + accessibility classes
[ ] Pulled a backup (where supported) and grepped for planted secrets
[ ] Tested Keychain migration on restore to a second test device
[ ] Confirmed durable secrets are excluded + hardware-bound + ThisDeviceOnly
[ ] Graded EVIDENCE; scored CVSS v4.0 with honest AV:P/L; graded chains
[ ] Mapped to MASVS-STORAGE and (verified) Mobile Top 10 category
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — `allowBackup`/`adb backup` extraction and iOS backup/Keychain-migration exposure are long-standing documented classes; cite the specific advisory in a deliverable.
- **FACT: Verify per target** — backup defaults, `adb backup` support, and Keychain class behavior are version-gated; confirm against the target OS.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — VERIFIED when the secret is recovered from the backup set; AV is usually Physical/Local, not Network.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-STORAGE (mas.owasp.org).
- OWASP MASTG v2.0.0 — backup / data extraction test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M9 Insecure Data Storage, M8 Security Misconfiguration.
- Android Developers — `allowBackup`, Auto Backup, `dataExtractionRules`/`fullBackupContent`.
- Apple — `NSURLIsExcludedFromBackupKey`, Keychain accessibility classes (`...ThisDeviceOnly`).
- MITRE ATT&CK for Mobile — data from local system / backup recovery (map technique ID).
