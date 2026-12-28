# Runtime Instrumentation & Root/Jailbreak-Detection Bypass (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Driving and modifying the app *as it runs* — the core dynamic-analysis skill · **MASVS:** MASVS-RESILIENCE · **Mobile Top 10 (2024):** M7 Insufficient Binary Protections *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Runtime hooking / evade analysis defenses *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Informational → High — defeating root/JB detection is usually a *prerequisite skill* (you need it to test the app at all), not a standalone High. It becomes a real finding when runtime defenses are the *only* thing protecting a sensitive flow, or when hooking reveals/forces a security decision the client should never have owned. Like all resilience, it's **defense-in-depth, not the boundary**.
>
> **Real-world impact:** Frida/Objection let a tester observe and rewrite the app live — read decrypted buffers, dump keys, flip boolean checks, bypass biometric/root/jailbreak gates, and trace exactly what the app sends. This page is both a *skill* (how to instrument and defeat anti-instrumentation so you can assess everything else) and a *finding* class (how robust the app's runtime self-protection actually is, and whether it's masking a client-side security mistake).

---

## 🧭 How To Read This Page

**Fundamentals → What Instrumentation Buys You → Phase 1 (hook) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** on a device you control, you can **inject into the running process** and change its behaviour — intercept function calls, read/modify arguments and return values, dump memory, and replace implementations. This is the single most powerful mobile-testing capability, and it's why **client-side security is not security**: anything the app decides at runtime, the tester (or an attacker on their own device) can rewrite at runtime.

**Root/jailbreak & anti-instrumentation detection** exist to *slow this down* — detect a rooted/jailbroken device, a debugger, an emulator, or a hooking framework and refuse to run or disable features. For legitimate testing, you often must **bypass these to see the app at all**; the *finding* is not "I bypassed root detection," it's either (a) root/JB detection was the *sole* protection on a sensitive flow and it fell trivially, or (b) hooking let you force a security decision that should have lived on the server.

**Glossary:**

```
Instrumentation     Injecting into a running process to observe/modify it (Frida).
Hook                Intercepting a function to read/alter its args/return or replace it entirely.
Objection           Frida-powered toolkit with ready commands (pinning/root/biometric bypass, dumps).
Root/Jailbreak      Elevated device access enabling full sandbox read + injection.
RASP                Runtime App Self-Protection: root/JB/debug/emulator/hook/Frida detection.
Anti-Frida/anti-debug  Specific RASP that looks for Frida artifacts / ptrace / debugger.
Early-exit / soft-fail  App crashes/exits vs silently degrades when it detects a hostile runtime.
```

**The honest framing:**

```
• Need to bypass root/JB/anti-Frida to TEST → prerequisite skill; note how hard it was.
• Hooking forces a security decision (biometric/isPremium/license) → the real finding is the
  CLIENT-SIDE control (→ auth / reversing pages), proven via instrumentation.
• Root/JB detection is the ONLY guard on a sensitive flow and falls to a stock script → RESILIENCE
  finding, severity set by the threat model (fraud/anti-cheat/high-assurance vs ordinary app).
```

---

## 📖 What Instrumentation Buys You (the catalogue)

```
OBSERVE
  • Trace API calls, crypto operations (dump keys/plaintext before encryption), network payloads
    pre-TLS, SQL queries, file access, WebView bridge traffic.
  • Dump memory, decrypted buffers, in-memory tokens/secrets.
  • Enumerate classes/methods, watch which code paths run.

MODIFY
  • Force return values: isJailbroken()->false, isRooted()->false, biometricSucceeded->true,
    isPremium->true, licenseValid->true.
  • Replace implementations; patch arguments; neuter checks without touching the binary.
  • Disable TLS pinning (→ comms page), root/JB detection, anti-debug, anti-Frida.

DEFEAT RASP (to proceed)
  • objection one-liners (sslpinning/root/biometrics bypass) for common implementations.
  • Custom Frida scripts for bespoke/native detection; libc/ptrace hooks for anti-debug.
```

---

## 🔍 Phase 1 — Get Hooked In

```
SETUP (test device you own)
  • Android: rooted device/emulator; frida-server matching the Frida client version + device arch.
  • iOS: jailbroken test device; Frida via the appropriate injection method for the OS version.
  • Confirm you can attach: frida-ps -U; objection -g <app> explore.

FIRST MOVES
  1. If the app exits/soft-fails on launch → RASP present; identify root/JB/anti-Frida/anti-debug.
  2. Bypass to proceed: objection (`android root disable` / `ios jailbreak disable`,
     `sslpinning disable`, `ios ui biometrics_bypass`) or targeted Frida hooks; for native/bespoke
     detection, hook the specific functions (or spawn with gadget).
  3. Once stable, instrument the real targets: crypto (dump keys/plaintext), storage reads,
     network, auth decisions, entitlement checks.

GRADE THE DEFENSE as you go
  • Fell to a stock objection command → WEAK runtime protection.
  • Needed custom native hooks / multiple layers / still fighting it → genuine RASP; note it.
```

---

## 🧪 Phase 2 — Proving It Safely

```
• CLIENT-SIDE DECISION (the real finding): hook the check and force it, then show the app grants
  the sensitive thing WITHOUT the real condition — e.g. biometricSucceeded->true unlocks the
  protected screen, or isPremium->true exposes paid features → EVIDENCE: VERIFIED the control is
  client-side. If the SERVER re-checks and nothing sensitive is actually granted, downgrade.
• SECRET/KEY EXTRACTION: hook the crypto API and capture the key/plaintext for YOUR test data /
  canary → VERIFIED the key is recoverable at runtime (redact real values).
• RASP WEAKNESS: show the root/JB/anti-Frida gate falls to a stock script → EVIDENCE: STRONG
  SIGNAL that runtime self-protection is weak; rate by threat model.
• Keep it to a TEST account / canary; don't harvest real users' in-memory data.
```

> The strongest, cleanest finding here is **forcing a client-side security decision and watching the app obey** — that single demonstration proves the control never belonged on the device. Bypassing root/JB detection to get there is routine testing, not the headline.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — Hook biometric → bypass local gate → stored token → ATO
  Force the biometric success → reach the protected flow / stored token (→ storage, auth pages) →
  replay against the API → account takeover.

Chain B — Hook entitlement → fraud/privilege
  Force isPremium/licenseValid/isAdmin → paid or privileged features; if the server trusts the
  client claim, real escalation (→ auth page, API repo).

Chain C — Dump keys/plaintext → break "encryption"
  Hook the crypto routine → recover the key/plaintext at runtime → decrypt stored/transmitted data
  (→ storage/comms pages).

Chain D — Disable pinning → full API assessment
  Runtime pinning bypass opens the backend for BOLA/BFLA/mass-assignment testing (→ API repo).

Chain E — Repackage persistence vs runtime-only
  Note the difference: runtime hooks need a controlled device each run; a repackaged build
  (→ reversing page) bakes the bypass in and redistributes it — different threat model.
```

---

## 🌍 Real-World Incidents

```
Runtime bypass of client-side security
  Defeating client-side biometric/root/license checks with Frida/Objection to unlock features or
  fraud is a routine, well-documented technique class. FACT: Likely as a class — cite the specific
  report you use.

RASP arms race
  Commercial RASP vs public bypass scripts is an ongoing cat-and-mouse; stock bypasses for common
  implementations are widely available. FACT: Likely as a class — confirm specifics per product.
```

> This is a technique class, not a CVE list. Cite the specific public write-up you reference; don't assert a CVE or product-specific claim from memory.

---

## 🧰 Tooling & Automation

```
• Core — Frida (+ frida-server/gadget), Objection (pinning/root/JB/biometric bypass, memory/
  keystore/filesystem helpers).
• Scripts — community universal-unpinning / root-bypass / anti-Frida-evasion scripts (adapt per
  app); frida-trace for quick call tracing.
• Supporting — jadx/Hopper to locate the functions to hook; magisk + denylist/hide for Android
  root-hiding; iOS jailbreak tooling appropriate to the OS version.
• Emulator/device — arch-matched frida-server; spawn-vs-attach depending on early RASP.
```

> Version-aware: Frida/Objection, frida-server arch, and OS-specific injection change constantly; record exact versions. Bypass scripts drift — expect to adapt hooks per app and per OS release.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain A** (biometric gate is decisional; hooking forces success → stored token → ATO):

```
Vector: CVSS:4.0/AV:P/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:N/SC:H/SI:H/SA:N

Reasoning:
  AV:P        realistic precondition is control of the device (lost/stolen/attacker's own device
              + root/JB). Use AV:L only if a co-resident/runtime path applies without physical
              control; justify whichever you pick.
  AC:L / AT:N straightforward with stock tooling once the check is located.
  PR:N / UI:N no app privileges / victim interaction for the extraction itself.
  VC:H / VI:H the unlocked token yields full account read + write via the API.
  SC:H / SI:H subsequent system = the backend account the token unlocks.
```

> EVIDENCE: reasoned, not official. **Attack Vector is the honesty test**: most runtime-bypass impact needs the attacker's *own/controlled* device (AV:P), so a rooted-device bypass of root detection — with no further consequence — is Low/Informational. The score rises only when the bypass unlocks something the *server* also honours (then the real finding is the client-side control, scored there).

---

## 🛡️ Remediation

```
1. Don't make security decisions on the device. The fix for "Frida flipped isPremium/biometric"
   is server-side enforcement — the client decision is UX, the server decides access.
2. Bind secrets cryptographically. Biometric → gate a Keystore/Keychain KEY (CryptoObject /
   SecAccessControl) so forcing a boolean yields nothing (→ auth page); don't hand out the secret
   on a success callback.
3. RASP as defense-in-depth, for the right threat model. Root/JB/debug/emulator/Frida detection +
   integrity + attestation (Play Integrity / App Attest) raise cost for fraud/anti-cheat/high-
   assurance apps — but enforce the attestation result SERVER-SIDE and assume a skilled attacker
   defeats on-device checks.
4. Layer and fail safe. Multiple independent detections, native + managed, with server-side
   verification; soft-degrade sensitive features rather than trusting the client when integrity
   is uncertain.
5. Minimise runtime secret exposure. Short-lived tokens, zeroize buffers, avoid long-lived keys
   in memory so a runtime dump yields little of lasting value.
```

---

## 📡 Detection & Logging (defender's view)

```
• On-device RASP can report root/JB/emulator/hook/Frida signals — but treat them as hints, verify
  server-side (attestation), and expect evasion.
• Backend: detect non-attested / tampered clients (Play Integrity / App Attest), anomalous API
  use inconsistent with a genuine app, impossible flows (sensitive action without the expected
  client steps), and token use from new devices.
• Catch decisional-security designs in CI/review (MASVS-RESILIENCE/AUTH) so there's nothing on the
  device worth forcing in the first place.
```

---

## 🧩 Platform Notes

```
• Android — frida-server must match arch + Frida version; magisk root-hiding vs detection is an
  arms race; Play Integrity for attestation; native detection (JNI) is harder to bypass than
  Java-layer checks.
• iOS — jailbreak method + Frida injection are tightly OS-version-dependent; App Attest /
  DeviceCheck for attestation; LAContext decisional biometrics fall to a hook, SecAccessControl-
  bound keys don't yield the secret.
• Both — a rooted/jailbroken device defeats on-device detection eventually; the only durable
  control is server-side enforcement + attestation, not client self-protection.
```

---

## 🧪 Build-a-Lab

```
• Build an app with (a) decisional root/JB + biometric checks and (b) a Keystore/Keychain-bound
  key; hook with objection/Frida and show (a) falls and (b) yields nothing.
• Add a naive isPremium flag; force it true at runtime; then move the decision server-side and
  show the hook stops mattering.
• Practise defeating a sample RASP (community target) and note how much effort each layer adds.
• OWASP MASTG resilience test cases + crackmes. FACT: confirm current recommended targets on
  mas.owasp.org.
```

Your own apps/test devices; root/jailbreak test devices only; test accounts/canaries; don't harvest real users' memory.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/root-jailbreak-bypass/`](labs/root-jailbreak-bypass/)** — a client-only root/jailbreak check is hooked open → move the decision to server-verified attestation. Dummy `CANARY-7F3A`, non-weaponized.

> **Your own app + rooted/jailbroken test device.** Bypassing detection is a *prerequisite skill*; the finding is what it was guarding.

**❌ Vulnerable (Android)** — a decisional root check that gates a sensitive flow:

```kotlin
if (RootUtil.isRooted()) { finish(); return }   // BUG: a boolean a hook flips; sole guard on the flow
openSensitiveFeature()
```

**🎯 Prove it** — hook the check to return false on your test device:

```bash
frida -U -f com.example.lab -l hook.js      # hook.js: Java.use('..RootUtil').isRooted.implementation = () => false
# the sensitive feature opens on a rooted device. EVIDENCE: STRONG SIGNAL if this was the only control.
```
```javascript
// hook.js
Java.perform(() => { Java.use('com.example.lab.RootUtil').isRooted.implementation = function(){ return false; }; });
```

**✅ Fixed** — don't rely on on-device checks; verify server-side and bind secrets:

```kotlin
// RASP (root/JB/Frida detection) is defense-in-depth for fraud/anti-cheat — assume it's defeated.
// The real control: Play Integrity / App Attest verified SERVER-SIDE + server-side authz, so a
// bypassed client still can't exceed the user's real permissions.
```

> "Bypassed root detection" is not the headline. The headline is the client-side decision it was protecting — proven by forcing it and watching the app obey.

---

## ✅ Tester's Checklist

```
[ ] Attached Frida/Objection (arch-matched frida-server / OS-appropriate iOS injection)
[ ] Identified any RASP (root/JB/emulator/debug/anti-Frida) and whether app exits or soft-fails
[ ] Bypassed detection to proceed; graded how hard it was (stock script vs custom native hooks)
[ ] Hooked and forced client-side security decisions (biometric/root/isPremium/license) and showed
    the app obeys
[ ] Checked whether the SERVER re-validates before scoring any forced-decision finding
[ ] Dumped keys/plaintext/tokens from memory/crypto hooks (test data/canary; redacted)
[ ] Disabled pinning at runtime to open the API for further testing (→ API work)
[ ] Scored the CONSEQUENCE; didn't inflate "bypassed root detection" into a standalone High;
    used an honest Attack Vector (usually AV:P — attacker's own device)
[ ] Graded EVIDENCE; CVSS v4.0 reasoned
[ ] Mapped to MASVS-RESILIENCE and (verified) Mobile Top 10 M7
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — runtime bypass of client-side biometric/root/license checks and the RASP-vs-bypass arms race as documented classes; cite the specific write-up in a deliverable.
- **FACT: Verify per target** — Frida/jailbreak/injection specifics are tightly OS- and version-dependent; confirm against the actual device/OS.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — "bypassed root/JB detection" is a prerequisite skill, not the headline; the finding is a forced client-side decision (VERIFIED) or a sole-guard RASP that falls trivially (STRONG SIGNAL). Attack Vector is usually AV:P (attacker's own device) — justify it.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-RESILIENCE (mas.owasp.org).
- OWASP MASTG v2.0.0 — resilience / anti-reversing / anti-tampering test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M7 Insufficient Binary Protections.
- Frida & Objection documentation.
- Android Developers — Play Integrity API; Apple — App Attest / DeviceCheck.
- MITRE ATT&CK for Mobile — runtime hooking / evade analysis defenses (map technique ID).
