# Reverse Engineering & Binary Protections (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** The shipped binary itself — what an attacker learns and changes by taking the app apart · **MASVS:** MASVS-RESILIENCE (+ MASVS-CODE) · **Mobile Top 10 (2024):** M7 Insufficient Binary Protections *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Software/app repackaging & tampering *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Informational → High — on its own, "the app can be decompiled" is low. It becomes serious when reversing reveals secrets/logic that *should have been server-side*, or when the absence of integrity/anti-tamper lets a **repackaged** app ship. Resilience is **defense-in-depth, never the security boundary** — frame it that way in every report.
>
> **Real-world impact:** Every shipped app is fully in the attacker's hands. Decompilation exposes hardcoded keys, endpoints, feature flags, and client-side "security" logic; weak or absent binary protections let an attacker patch checks out, repackage, and redistribute (fraud, piracy, trojanised clones). This page is how I reverse an app, extract what matters, and rate resilience **honestly** — without overselling obfuscation as a control.

---

## 🧭 How To Read This Page

**Fundamentals → What Reversing Yields → Phase 1 (take it apart) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** the binary is **not a secret**. Anyone can download the APK/IPA and decompile it. So two separate questions matter: (1) *what does reversing reveal that should never have been in the client?* (secrets, server-side-worthy logic), and (2) *can the attacker modify and repackage the app* because integrity/anti-tamper is weak? The first is a **data/logic** problem; the second is a **resilience** problem. Keep them distinct — they have different severities and different fixes.

**Why resilience ≠ security:** obfuscation, root detection, anti-debug, and integrity checks **raise the cost** of attack; they do not make the app secure. A determined attacker on their own device defeats all of them. They matter for *anti-fraud / anti-piracy / anti-cheat* threat models (where the user is the adversary), not as a substitute for server-side controls. Reporting "no obfuscation" as a high by itself is wrong; reporting "a hardcoded signing/API key recoverable by trivial decompilation" is right.

**Glossary:**

```
Static reversing   Decompiling/disassembling without running the app (jadx, Ghidra, Hopper).
Smali              Human-editable disassembly of Android DEX bytecode (patch + reassemble).
Repackaging        Modify → rebuild → re-sign an app with your own key → install the tampered build.
Obfuscation        Renaming/control-flow/string hiding (R8/ProGuard, commercial protectors) — slows RE.
Anti-tamper / integrity  App checks its own signature/checksum to detect modification.
RASP               Runtime App Self-Protection: root/JB/debug/hook/emulator detection at runtime.
Native code        .so (Android) / compiled Mach-O (iOS) — harder to read than managed bytecode.
```

**The honest framing per finding:**

```
• Recovered a SECRET / server-worthy logic from the binary → DATA/LOGIC finding (can be High).
• App has no integrity check and repackages/re-signs cleanly → RESILIENCE finding (severity set
  by the threat model: fraud/piracy/cheat = matters; otherwise defense-in-depth note).
• Obfuscation weak/absent → usually an Informational/Low resilience note, NOT a standalone High.
```

---

## 📖 What Reversing Yields (the catalogue)

```
SECRETS & CONFIG (the high-value finds)
  • Hardcoded API keys, signing keys, cloud creds, third-party SDK secrets (→ secrets page).
  • Backend endpoints, hidden/staging hosts, debug/admin flags, feature toggles.
  • Encryption keys/IVs baked into the app (makes "encryption" reversible — → storage page).

CLIENT-SIDE LOGIC THAT SHOULD BE SERVER-SIDE
  • Entitlement/"isPremium"/"isAdmin" decisions; license checks; promo/discount logic.
  • Business rules, validation, or "security" checks the client enforces (→ auth page).

RESILIENCE GAPS
  • No code obfuscation (symbol/class/method names intact → trivial comprehension).
  • No anti-tamper/integrity (signature/checksum) → repackage + re-sign works.
  • No/weak RASP (root/JB/debug/emulator/hook detection) → instrumentation unimpeded
    (→ runtime instrumentation page).
  • Debuggable build shipped; verbose logging; debug symbols left in native libs.
```

---

## 🔍 Phase 1 — Take It Apart

```
ANDROID
  1. Pull the APK (adb, or from the device/store on a test account). Split APKs/AAB → merge.
  2. Decompile: jadx (Java), apktool (resources + smali). Read AndroidManifest, strings, assets.
  3. Hunt secrets/config: grep for key|secret|token|http|https|password|BuildConfig; check
     res/values, assets/, and native libs (strings on *.so).
  4. Identify client-side logic: entitlement checks, custom crypto, "security" validations.
  5. Assess resilience: obfuscation level (meaningful names?), integrity checks, RASP, debuggable.

iOS
  1. Obtain a DECRYPTED IPA from a test device (frida-ios-dump) — App Store binaries are FairPlay-
     encrypted; you must decrypt on-device first.
  2. Inspect with Hopper/Ghidra/class-dump; read Info.plist, embedded resources, strings.
  3. Same hunts: secrets, endpoints, client-side logic, obfuscation/anti-tamper presence.

TRIAGE SHORTCUT
  • MobSF for a fast static pass (hardcoded secrets, config, protections) — then verify by hand.
```

---

## 🧪 Phase 2 — Proving It Safely

```
• SECRET recovery → show the extracted key/endpoint (REDACT real secrets: first/last 4 + length)
  and, where safe, demonstrate it works against a TEST resource you own → EVIDENCE: VERIFIED.
• CLIENT-SIDE LOGIC → show the decompiled check (e.g. isPremium returns from a local flag) and
  then show flipping it changes behaviour → VERIFIED that the control is client-side. If the
  SERVER re-checks, record it as non-exploitable and downgrade.
• REPACKAGING → on YOUR test build, patch a trivial, harmless marker (e.g. change a label or make
  a client check pass), rebuild + re-sign, install, and show it runs → VERIFIED no integrity
  control. Use a benign change — never ship or distribute a tampered third-party app.
• OBFUSCATION/RASP absence → analysis-level observation → STRONG SIGNAL / Informational depending
  on threat model.
```

> Keep tampering **benign and local**: flip a harmless flag in your own test build to prove no integrity check exists — you do not need a working fraud/piracy build to demonstrate the gap. Redact any real secrets you recover.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — Hardcoded key → backend/cloud access
  API/cloud key in the binary → call the backend directly / reach cloud resources (→ Cloud repo)
  → data access with no app involved.

Chain B — Client-side entitlement → fraud / privilege
  Decompiled "isPremium"/license logic → patched or flipped → paid features free; if the server
  trusts it, real escalation (→ auth page, API repo).

Chain C — No integrity → repackaged trojan
  Patch out checks, inject code, re-sign → trojanised clone distributed via third-party stores →
  users run attacker code with the app's identity.

Chain D — Reversed crypto → at-rest decryption
  Key/algorithm recovered from the binary → decrypt locally stored data (→ storage page).

Chain E — Exposed endpoints → wider API attack
  Hidden/staging/admin hosts found in the binary → new API attack surface (→ API repo).
```

---

## 🌍 Real-World Incidents

```
Hardcoded secrets in shipped apps
  Public research and automated scans repeatedly find API/cloud keys in Android/iOS binaries.
  FACT: Likely as a class — cite the specific study/CVE/report you use.

Repackaged / trojanised apps
  Modified clones with injected malware, redistributed via third-party stores, are a well-
  documented ecosystem threat. FACT: Likely as a class — cite the specific campaign/advisory.
```

> These are classes, not single CVEs. Cite the specific public report you reference and confirm it; don't assert a CVE or statistic from memory.

---

## 🧰 Tooling & Automation

```
• Android static — jadx, apktool, Ghidra (native .so), bytecode-viewer; apksigner/uber-apk-signer
  (re-sign test builds); apkid (detect packers/obfuscators).
• iOS static — frida-ios-dump (decrypt), Hopper/Ghidra, class-dump, otool/nm, plutil.
• Triage — MobSF (secrets, config, protection flags) as leads; Semgrep/mobile rules for code.
• Secret hunting — trufflehog/gitleaks-style scanning over decompiled sources + strings on natives.
```

> Version-aware: record tool + build-tool versions; obfuscators and iOS decryption workflows change per OS release. Treat scanner output as leads; confirm each secret/logic finding by hand.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain A** (a live backend/cloud key recovered by trivial decompilation of the shipped app):

```
Vector: CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:N/SC:H/SI:H/SA:N

Reasoning:
  AV:N        the recovered key is used remotely against the backend/cloud.
  AC:L / AT:N anyone can download + decompile the app; no special conditions.
  PR:N / UI:N no privileges or victim interaction — the binary is public.
  VC:H / VI:H the key's scope on the backend (read + write) drives impact.
  SC:H / SI:H subsequent systems = whatever the key unlocks.
```

> EVIDENCE: reasoned, not official. **Score the consequence, not the act of reversing.** "App is decompilable / unobfuscated" with no recovered secret or server-trusted logic is Informational/Low — do not inflate it. The high score here comes from the *key's backend scope*, not from the fact that reversing was possible.

---

## 🛡️ Remediation

```
1. Nothing in the client is secret. Don't ship API/signing/cloud/encryption keys in the binary;
   move secrets and trust decisions server-side; fetch per-session short-lived tokens.
2. Server is the authority. Entitlement, licensing, pricing, and "security" checks must be
   enforced server-side; the client may mirror them for UX only.
3. Integrity & anti-tamper (for the right threat model). Signature/checksum verification,
   Play Integrity / App Attest / DeviceCheck for apps facing fraud/piracy/cheat — as
   defense-in-depth, with server-side enforcement of the attestation result.
4. Obfuscation as cost, not control. R8/ProGuard (Android) and commercial protectors raise the
   bar for reversing; never rely on them to protect a secret that shouldn't be there.
5. Harden the build. No debuggable release builds; strip native debug symbols; remove verbose
   logging; remove staging/admin endpoints and debug flags from production.
6. RASP where justified. Root/JB/debug/emulator/hook detection for high-risk apps — but assume a
   skilled attacker defeats it, so it supplements, never replaces, server-side security.
```

---

## 📡 Detection & Logging (defender's view)

```
• This is largely a build-time property — gate it in CI: secret scanning of the built artifact,
  check for debuggable/verbose builds, confirm obfuscation/anti-tamper presence (MASVS-RESILIENCE/
  MASVS-CODE).
• Runtime/backend: server-side attestation (Play Integrity / App Attest) can flag tampered/
  repackaged clients and non-genuine installs; detect API traffic that doesn't match a genuine,
  attested app; monitor third-party stores for clones.
• Rotate any key found in a binary immediately and treat it as compromised.
```

---

## 🧩 Platform Notes

```
• Android — DEX → smali is very readable; R8 is default but apps often disable/weaken it; AAB/
  split-APK merging needed; Play Integrity API for attestation; native .so raises the bar modestly.
• iOS — App Store binaries are FairPlay-encrypted (decrypt on a test device first); Swift/ObjC
  metadata still leaks a lot; App Attest / DeviceCheck for attestation; harder to repackage at
  scale than Android, but jailbroken-device tampering is routine.
• Hybrid — JS/Dart bundles (React Native/Flutter) are often trivially readable (→ hybrid page),
  frequently exposing logic and secrets with little effort.
```

---

## 🧪 Build-a-Lab

```
• Build an app with a hardcoded API key + a client-side isPremium flag; decompile with jadx,
  recover the key, flip the flag in smali, re-sign, install, and watch it run — then move the key
  and the check server-side and show the attack dies.
• Repeat on iOS with a decrypted test IPA (your own app) to practise class-dump/Hopper flow.
• OWASP MASTG resilience/reverse-engineering test cases + community crackmes. FACT: confirm
  current recommended targets on mas.owasp.org.
```

Your own apps/test devices; benign, local tampering only; never distribute a modified third-party app.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/reversing-binary-protections/`](labs/reversing-binary-protections/)** — a client-side signing key is recovered from the decompiled app → server-side minting. Dummy `CANARY-7F3A`, non-weaponized.

> **Your own app.** Decompile a build you made and recover what shouldn't be in it. Score the *consequence*, not the act of reversing.

**❌ Vulnerable (Android)** — a backend key baked into the app:

```kotlin
object Config { const val API_KEY = "FAKE-AKIA-LAB-EXAMPLE" }   // BUG: public client == public key
```

**🎯 Prove it** — decompile the APK you built and grep it out (no obfuscation needed):

```bash
jadx -d out app-release.apk
grep -rniE "AKIA|api[_-]?key|secret|bearer" out/   # => FAKE-AKIA-LAB-EXAMPLE
strings lib/arm64-v8a/*.so | grep -i canary        # native libs leak too
# EVIDENCE: VERIFIED the secret is recoverable. Severity = the key's SCOPE, not "it decompiles".
```

**✅ Fixed** — the secret never ships; obfuscation/attestation are only defense-in-depth:

```kotlin
// fetch a short-lived, scoped token from YOUR backend at runtime; nothing sensitive in the binary
val token = api.exchangeDeviceAttestation(playIntegrityToken())   // server verifies + issues
```
```gradle
buildTypes { release { isMinifyEnabled = true } }   // R8 raises cost; it does NOT protect a shipped secret
```

> "Unobfuscated" alone is Informational. "A live backend key recoverable by trivial decompilation" is High — rate the recovered consequence.

---

## ✅ Tester's Checklist

```
[ ] Obtained the artifact (APK/AAB; decrypted IPA via frida-ios-dump for iOS)
[ ] Decompiled (jadx/apktool/Hopper/Ghidra); read manifest/plist, resources, native strings
[ ] Hunted hardcoded secrets/keys/endpoints/flags (grep + secret scanners) — verified by hand
[ ] Identified client-side logic that should be server-side (entitlement/license/"security")
[ ] Assessed obfuscation, integrity/anti-tamper, RASP, debuggable, debug symbols
[ ] Proved repackaging on a TEST build with a benign change; re-signed + ran it
[ ] Checked whether the SERVER re-validates any client-side logic before scoring it
[ ] Scored the CONSEQUENCE (recovered secret/logic), not the act of reversing; didn't inflate
    "unobfuscated" into a standalone High
[ ] Graded EVIDENCE; CVSS v4.0 reasoned; redacted real secrets
[ ] Mapped to MASVS-RESILIENCE / MASVS-CODE and (verified) Mobile Top 10 M7
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — hardcoded secrets in shipped binaries and repackaged/trojanised apps as documented classes; cite the specific study/advisory in a deliverable.
- **FACT: Verified (platform behavior)** — iOS App Store binaries are FairPlay-encrypted and must be decrypted on-device before static analysis; Android DEX decompiles readily.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — resilience (obfuscation/anti-tamper/RASP) is defense-in-depth, not the boundary; grade "reversible" by the *consequence recovered*, not by the reversibility itself.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-RESILIENCE, MASVS-CODE (mas.owasp.org).
- OWASP MASTG v2.0.0 — reverse engineering & resilience test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M7 Insufficient Binary Protections.
- Android Developers — R8/ProGuard, Play Integrity API.
- Apple — App Attest / DeviceCheck; code-signing & FairPlay.
- jadx / apktool / Ghidra / Hopper / frida-ios-dump / MobSF documentation.
- MITRE ATT&CK for Mobile — app repackaging / tampering (map technique ID).
