# Insecure Data Storage (iOS & Android) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Data at rest on the device · **MASVS:** MASVS-STORAGE (and MASVS-CRYPTO for how it's protected) · **Mobile Top 10 (2024):** M9 Insecure Data Storage (+ M1 Improper Credential Usage) *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Access/Steal Application/Local Data *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Medium → High — the most common real finding on mobile, and the one clients most often underestimate. Severity is set by *what* is stored and *how reachable* the device is (lost/stolen, backup, shared, rooted/jailbroken, malware with storage access).
>
> **Real-world impact:** Mobile apps hold tokens, PII, payment hints, chat history, health data, and cached API responses. "It's on the user's own phone" is not a control — backups, device theft, forensic extraction, shared/rooted devices, and other apps on a mis-segmented storage area all read that data. This page is how I find, prove (safely), and rate at-rest exposure on iOS and Android.

---

## 🧭 How To Read This Page

**Fundamentals → What Gets Stored Where → Phase 1 (find) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.** Start at the top if mobile storage is new to you; jump to Phase 1 if you just want the test flow.

---

## 🟢 Start Here — Fundamentals

**The one idea:** the device filesystem is *attacker-reachable*. The OS gives apps a private sandbox, but "private" means *other apps can't trivially read it on a healthy device* — it does **not** mean encrypted-at-rest against someone who has the device, a backup, or root/jailbreak. Sensitive data must be protected by **the OS keystore + data-protection**, not by obscurity of location.

**Why this is the #1 mobile finding:** developers treat the sandbox as a safe. They drop tokens in `SharedPreferences`/`NSUserDefaults`, cache API JSON to disk, log sensitive values, and let the OS back it all up to the cloud. None of that survives a stolen phone or a forensic image.

**Glossary:**

```
Sandbox            The app's private directory (iOS: app container; Android: /data/data/<pkg>).
Data-at-rest       Anything persisted to the device: files, prefs, DBs, caches, logs, backups.
Keychain (iOS)     OS-managed secure store for small secrets; entries have an ACCESSIBLE class.
Keystore (Android) OS/hardware-backed key store (TEE / StrongBox); holds KEYS, not arbitrary blobs.
Data Protection    iOS file-encryption classes tied to device-lock state (NSFileProtection…).
FBE                Android File-Based Encryption: Credential Encrypted (CE) vs Device Encrypted (DE).
Backup             iCloud/iTunes (iOS) and Android Auto Backup / adb backup — offloads data off-device.
```

**The mental model — three questions per data item:**

```
1. Is it SENSITIVE? (token, PII, PAN hint, health, crypto key, chat, precise location)
2. WHERE is it? (prefs / DB / file / cache / log / keychain-keystore / backup)
3. HOW is it protected? (plaintext? app-rolled crypto with a key next to it? OS keystore +
   lock-tied data-protection? hardware-backed?)
```

---

## 📖 What Gets Stored Where (the catalogue)

```
ANDROID
  • SharedPreferences / DataStore   XML/Proto in the sandbox — plaintext unless you encrypt.
  • SQLite / Room                   App DBs; often cached API data & tokens in cleartext.
  • Internal files / cache          /data/data/<pkg>/files|cache — plaintext by default.
  • External/scoped storage         /sdcard — historically world-ish; scoped storage (API 29+)
                                    narrows it, but MediaStore/shared dirs still leak.
  • Logs (logcat)                   Sensitive values logged = readable (esp. pre-API-level limits,
                                    rooted devices, bug reports).
  • Android Keystore                Correct place for KEYS (TEE/StrongBox). Not for blobs.
  • EncryptedSharedPreferences      androidx.security:security-crypto — DEPRECATED Apr 2025
                                    (v1.1.0-alpha07). Still seen in the wild; now → Keystore
                                    directly, or DataStore + Tink. FACT: Verified this session.
  • Auto Backup / adb backup        allowBackup=true (default historically) → data offloaded.

iOS
  • NSUserDefaults / plist          Plaintext in the container — never put secrets here.
  • Keychain                        Correct place for small secrets; set a strict ACCESSIBLE class.
  • Core Data / SQLite / files      Protected only as strongly as the Data Protection class.
  • Caches / tmp / snapshots        URLCache, WKWebView cache, and the app-switcher SNAPSHOT
                                    (screenshot of last screen) can capture sensitive UI.
  • Pasteboard                      General pasteboard is cross-app; copied secrets leak.
  • iCloud/iTunes backup            Keychain items with …ThisDeviceOnly stay out of backups.
```

**The recurring failures:** secrets in prefs/plist/NSUserDefaults; tokens in SQLite/Room cleartext; app-rolled crypto with the key hardcoded or stored beside the ciphertext (so it's obfuscation, not encryption); over-broad iOS Keychain accessible class (`kSecAttrAccessibleAlways`-style); Android keys not hardware-backed; `allowBackup=true`; sensitive data in logs; the iOS app-switcher snapshot leaking the last screen.

---

## 🔍 Phase 1 — Find It

```
SETUP
  • Use a test build on a device/emulator you control; root (Android) / jailbreak (iOS) a TEST
    device for filesystem access — never the client's user devices.
  • Exercise the app fully first (log in, make transactions) so data is actually written.

ANDROID
  1. Pull the sandbox: adb shell run-as <pkg> (debuggable) or, on root, read /data/data/<pkg>/.
  2. Inspect shared_prefs/*.xml, databases/*.db (sqlite3 / DB Browser), files/, cache/.
  3. grep for token|password|secret|authorization|bearer|jwt|card|ssn across the sandbox.
  4. Check logcat during use for sensitive values.
  5. Read the manifest: android:allowBackup, exported storage, debuggable.
  6. Check external/shared storage + MediaStore writes.

iOS
  1. On a jailbroken test device, inspect the app container (…/Data/Application/<UUID>/).
  2. Read NSUserDefaults plist, Library/Preferences, Documents, Caches, tmp.
  3. Dump the Keychain (e.g. objection / keychain-dumper) and check ACCESSIBLE classes.
  4. Check for the app-switcher snapshot capturing sensitive screens.
  5. Check Data Protection class on sensitive files (NSFileProtection…).

TOOLING SHORTCUT
  • MobSF static+dynamic to triage; objection for live filesystem/keychain; then verify by hand.
```

---

## 🧪 Phase 2 — Proving It Safely

```
• Store a KNOWN CANARY through the app (log in with a test account; type a unique marker like
  CANARY-7F3A into a notes/field), then show it lands on disk in plaintext → EVIDENCE: VERIFIED
  (you controlled the input and recovered it at rest). This avoids exposing real user data.
• For tokens: show the real session token present in prefs/DB/plist cleartext, then redact it in
  the report (show first/last 4 chars + length).
• "Encrypted" claims: if the app encrypts but stores the key in the sandbox / hardcoded, recover
  the key and decrypt the canary → VERIFIED that it's obfuscation, not protection.
• Keychain/Keystore: show the ACCESSIBLE class / lack of hardware backing (analysis) → grade
  STRONG SIGNAL unless you demonstrate extraction (e.g. backup/forensic path) → then VERIFIED.
```

> Prefer a **canary** over real PII. You don't need to exfiltrate a user's data to prove at-rest exposure — recovering your own planted marker (or your own test-account token) from plaintext storage is the proof. Redact any real values that do appear.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — Stored token → account takeover
  Session/refresh token in cleartext prefs/DB → lifted via backup/theft/malware → replay against
  the API (→ the API/AppSec repos) → full account access without the password.

Chain B — Weak at-rest + backup = remote-ish theft
  allowBackup / iCloud backup includes sensitive files → attacker who gets the backup (not the
  phone) reads the data → broadens the attacker population well beyond "has the device".

Chain C — Cached API data → data breach
  App caches full PII/health/financial API responses to SQLite → device compromise = bulk PII.

Chain D — Hardcoded crypto key → systemic
  A key hardcoded to protect local data is often the SAME key/approach across all installs →
  one extraction breaks every user's data.

Chain E — Mobile → cloud
  A cloud/storage credential cached on-device (→ Cloud repo: Secrets-In-Cloud) unlocks backend
  resources directly.
```

---

## 🌍 Real-World Incidents

```
At-rest token / PII exposure is the most-reported mobile class
  Cleartext tokens and cached PII in mobile sandboxes/backups are repeatedly found in public
  mobile audits and disclosures. FACT: Likely as a class — cite the specific report/CVE you use.

JetSec Crypto deprecation (ecosystem shift, not a breach)
  androidx.security:security-crypto deprecated Apr 2025 (v1.1.0-alpha07); EncryptedSharedPreferences
  etc. deprecated → apps that leaned on it must migrate to Keystore / DataStore+Tink.
  FACT: Verified this session (Android developer docs + fork/announcements).
```

> At-rest storage is a weakness class, not a single CVE. Cite the specific public audit/CVE you reference and confirm it; don't assert a CVE from memory.

---

## 🧰 Tooling & Automation

```
• Triage / static+dynamic — MobSF (APK/IPA), jadx/apktool (Android decompile), class-dump/
  Hopper/Ghidra (iOS), r2/radare.
• Live device — Frida + objection (filesystem, keychain dump, NSUserDefaults, SQLite, prefs).
• DB / file — sqlite3, DB Browser for SQLite; plutil / plist editors (iOS).
• Android specifics — adb (run-as, backup), scrcpy; check manifest with aapt/apkanalyzer.
• iOS specifics — keychain-dumper (test devices), frida-ios-dump for the decrypted app.
```

> Version-aware: record tool + OS versions; iOS/Android storage behavior shifts per release. Prefer canary-based proof; treat MobSF output as *leads*, verify by hand.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain A** (session token stored cleartext; recoverable via device/backup; → ATO):

```
Vector: CVSS:4.0/AV:P/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:N/SC:H/SI:H/SA:N

Reasoning:
  AV:P        physical/local reach to the device or its backup is the realistic precondition
              (use AV:L where a co-resident app/backup-sync path applies; AV:N only if a remote
              bug exposes it — justify whichever you pick).
  AC:L / AT:N straightforward once you have the sandbox/backup.
  PR:N / UI:N no app privileges or victim interaction for the extraction itself.
  VC:H / VI:H the recovered token yields full read + write on the account via the API.
  SC:H / SI:H subsequent system = the backend account/data the token unlocks.
```

> EVIDENCE: reasoned, not official. The **Attack Vector** is the crux and the most-argued metric for mobile at-rest findings — be explicit about whether impact requires physical access, a co-resident app, or a backup, because it moves the score materially. Score by data sensitivity × reachability.

---

## 🛡️ Remediation

```
1. Don't store it if you don't need it. The cheapest fix: keep sensitive data server-side;
   fetch on demand; don't cache full PII/financial responses to disk.
2. Secrets → the OS secure store.
   • iOS: Keychain with a strict ACCESSIBLE class — prefer kSecAttrAccessibleWhenUnlocked
     (…ThisDeviceOnly to exclude from backups); never …Always.
   • Android: keys in the Android Keystore, hardware-backed (TEE/StrongBox) where available;
     since JetSec Crypto is deprecated, use Keystore directly (or DataStore + Tink) rather than
     EncryptedSharedPreferences.
3. Protect files by lock state. iOS Data Protection (NSFileProtectionComplete where feasible);
   Android rely on FBE/CE and keep secrets out of DE storage.
4. Kill the leaks. No sensitive values in logs; disable the iOS app-switcher snapshot for
   sensitive screens; clear sensitive pasteboard; scope/avoid external storage.
5. Turn off over-broad backup. android:allowBackup=false (or precise backup rules); keep
   device-only keychain items out of iCloud/iTunes backups.
6. Don't roll your own crypto, and never store the key beside the ciphertext.
```

---

## 📡 Detection & Logging (defender's view)

```
• This is a build-time/property problem — catch it in CI: static scan (MobSF/MASTG-aligned) for
  cleartext prefs/DBs, hardcoded keys, allowBackup=true, weak keychain classes, sensitive logging.
• Runtime signals are thin (it's on-device) — focus on backend: detect token replay from new
  devices/IPs (ties to session/anomaly detection), short token lifetimes, and re-auth on
  sensitive actions so a lifted token has limited value.
• Enforce MASVS-STORAGE checks as a release gate.
```

---

## 🧩 Platform Notes

```
• Android — scoped storage (API 29+) limits /sdcard but shared/MediaStore still leaks;
  allowBackup historically defaulted true; JetSec Crypto deprecated (Apr 2025) → Keystore/
  DataStore+Tink; hardware backing varies (StrongBox not on all devices).
• iOS — Keychain ACCESSIBLE class is the key decision; Data Protection depends on a passcode
  being set; app-switcher snapshots and WKWebView caches are classic leaks; …ThisDeviceOnly
  items are excluded from backups.
• Rooted/jailbroken — assume full sandbox read; many at-rest controls assume an unrooted device,
  so note that in the report's threat model.
```

---

## 🧪 Build-a-Lab

```
• Build your own tiny app that writes a token to SharedPreferences/NSUserDefaults in cleartext;
  recover it; then migrate to Keystore/Keychain and show it's gone from plaintext.
• OWASP MASTG "crackmes" and intentionally-vulnerable apps (e.g. community iGoat / InsecureBank-
  style targets) for storage labs. FACT: confirm the current recommended targets on the MAS site.
• Toggle allowBackup and pull an adb backup to see the difference.
```

Test devices/apps you own; root/jailbreak only test devices; use canaries, not real PII.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> Self-contained, deliberately vulnerable, **your own throwaway app + test device only**. Full runnable sample (Kotlin + Swift, both platforms): **[`labs/insecure-storage/`](labs/insecure-storage/)**. Dummy token `CANARY-7F3A` — no real data.

**❌ Vulnerable (Android)** — session token written to `SharedPreferences` in cleartext:

```kotlin
val prefs = context.getSharedPreferences("auth", Context.MODE_PRIVATE)
prefs.edit().putString("session_token", "CANARY-7F3A").apply()   // BUG: cleartext at rest
```

**🎯 Prove it** — recover it from the sandbox as someone with the device (rooted/emulator, or debuggable `run-as`):

```bash
adb shell "run-as com.example.lab cat /data/data/com.example.lab/shared_prefs/auth.xml"
# => <string name="session_token">CANARY-7F3A</string>   # EVIDENCE: VERIFIED (planted + recovered at rest)
adb shell "run-as com.example.lab grep -r CANARY /data/data/com.example.lab/"   # sweep prefs/DBs/files
```

**✅ Fixed** — AES-GCM key in the Android Keystore; only ciphertext persists (`EncryptedSharedPreferences` is deprecated since Apr 2025, so use Keystore directly):

```kotlin
val c = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE, keystoreKey()) }
val ct = c.doFinal("CANARY-7F3A".toByteArray())   // store Base64(c.iv) + Base64(ct); key never leaves Keystore
// re-run the grep above → no CANARY. Finding closed.
```

*(iOS equivalent — `NSUserDefaults` plist leak → Keychain with `kSecAttrAccessibleWhenUnlockedThisDeviceOnly` — is in the lab folder.)*

---

## ✅ Tester's Checklist

```
[ ] Exercised the app fully so data is actually written (logged in, transacted)
[ ] Enumerated prefs / DataStore / SQLite-Room / files / cache / logs / external storage
[ ] Checked iOS NSUserDefaults/plist, Keychain ACCESSIBLE classes, Data Protection, snapshots
[ ] grep'd the sandbox for token|secret|card|jwt|password; checked logcat
[ ] Checked manifest: allowBackup, debuggable, exported storage (Android)
[ ] Verified any "encryption" isn't key-beside-ciphertext obfuscation (recover key + decrypt canary)
[ ] Proved exposure with a CANARY / test-account token; redacted any real values
[ ] Graded EVIDENCE (VERIFIED vs STRONG SIGNAL); scored CVSS v4.0 with an explicit Attack Vector
[ ] Mapped to MASVS-STORAGE / MASVS-CRYPTO and (verified) Mobile Top 10 category
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Verified** — JetSec Crypto (`androidx.security:security-crypto`) deprecated Apr 2025 at v1.1.0-alpha07; EncryptedSharedPreferences/EncryptedFile/MasterKey deprecated (Android developer docs).
- **FACT: Likely (class)** — cleartext tokens/PII at rest as the most-common mobile finding; cite the specific audit/CVE in a deliverable.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number mapping not asserted here; confirm on attack.mitre.org / mas.owasp.org per engagement.
- **EVIDENCE note** — prefer canary-based VERIFIED proof; keychain/keystore weakness is STRONG SIGNAL until extraction is demonstrated. CVSS Attack Vector is the decisive, contestable metric — justify it.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-STORAGE, MASVS-CRYPTO (mas.owasp.org).
- OWASP MASTG v2.0.0 — storage test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M9 Insecure Data Storage, M1 Improper Credential Usage.
- Android Developers — androidx.security.crypto package (deprecation); Android Keystore; DataStore.
- Apple — Keychain Services, Data Protection, `kSecAttrAccessible` classes.
- MITRE ATT&CK for Mobile — local/application data access (map technique ID).
