# Repackaging, Anti-Tamper & MASVS-Resilience (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Integrity of the shipped app against tampering, repackaging & analysis · **MASVS:** MASVS-RESILIENCE (R-1 platform integrity, R-2 anti-tamper, R-3 anti-static-analysis) · **Mobile Top 10 (2024):** M7 Insufficient Binary Protections, M8 Security Misconfiguration *(FACT: verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Repackaged application / code manipulation *(technique by name; confirm `Txxxx` ID — FACT: Unverified for the specific ID)*
>
> **Severity:** context-dependent — resilience is **scoped only for apps handling high-value data or facing a sophisticated threat model**, not applied universally. For a banking/payments/DRM app it's High; for a low-risk app it may be out of scope entirely.
>
> **Real-world impact:** Resilience is the one category that is *defense-in-depth by design* — it raises attacker cost, it does not provide a hard security boundary. Repackaging (modify + re-sign + redistribute a trojanized clone), weak integrity checks (a client-only "am I tampered?" boolean that's hooked out), and trivial static analysis (no obfuscation/symbol stripping) matter for the right threat model. The tester's job is to (1) confirm the app is **in scope** for resilience, (2) show the control is bypassable, and (3) grade it as **defense-in-depth**, never as the control that protects a secret.

---

## 🧭 How To Read This Page

**Fundamentals → The Resilience Surface Map → Phase 1 (enumerate) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Hands-On → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** resilience controls (integrity, anti-tamper, anti-analysis) make the app **harder to clone, modify, and study** — but every one of them runs on hardware the attacker controls, so each is *bypassable given effort*. They are only meaningful (a) for high-value apps and (b) when the **real** security decision still lives server-side.

**Why this matters as its own topic:** it's easy to conflate this with the runtime/root page (hooking a check) or the reversing page (recovering a secret). Resilience is the distinct question of **whether the shipped artifact can be trusted to be the one you built** — repackaging, re-signing, integrity verification, and how much analysis the binary resists. The MASVS scoping note is central: **don't over-report resilience on an app that isn't in scope for it.**

**Glossary:**

```
Repackaging           Decompile → modify (ads, trojan, remove checks) → re-sign → redistribute.
Signature/integrity   App verifies its own signing cert / a server attests the build hash.
  verification
Anti-tamper (R-2)     Detects modification of code/resources at runtime; responds (degrade/exit/report).
Anti-static-analysis  Obfuscation, string encryption, symbol stripping — slows reversing (R-3).
  (R-3)
Platform integrity    Play Integrity / App Attest — server-verified device+app integrity signal (R-1).
Scoping (L1/L2/R)     MASVS resilience (R) applies only to apps that need it — scoped per engagement.
```

---

## 📖 The Resilience Surface Map (the catalogue)

- **Repackaging** — clone the app, strip checks or inject code, re-sign with an attacker key, redistribute (sideload/third-party store).
- **Weak integrity check** — client-only "tampered?" boolean, hookable/removable; no server-side build attestation.
- **No signature verification** — app doesn't check its own signing certificate, so a re-signed clone runs happily.
- **Trivial static analysis** — no obfuscation/symbol stripping; logic and strings are plainly readable (feeds the reversing surface).
- **Over-scoped / under-scoped resilience** — resilience asserted on a low-value app (noise) or missing on a high-value one (real gap).

---

## 🔍 Phase 1 — Enumerate The Surface

- Confirm **scope**: does this app handle high-value data / face a sophisticated threat model? If not, resilience may be out of scope — say so.
- Check for signature/integrity verification (client and/or server-attested) and for a platform-integrity signal (Play Integrity / App Attest).
- Assess static-analysis resistance: obfuscation, string encryption, stripped symbols (Android R8/ProGuard; iOS symbol stripping).
- Identify any client-only integrity/tamper checks that gate behavior.

---

## 🧪 Phase 2 — Proving It Safely

On **your own** throwaway app:

```bash
# Repackage YOUR OWN app: decompile, flip a resource/strip a check, rebuild, re-sign with a debug key
apktool d app-release.apk -o out/ && apktool b out/ -o repacked.apk
apksigner sign --ks debug.keystore repacked.apk
# Install YOUR repacked app on YOUR device; confirm it runs (no signature/integrity check fired).
# Hook a client-only integrity/tamper check with Frida and confirm it flips.
```

Only ever repackage apps you own. Demonstrate that the clone runs and/or the integrity check is
bypassed. **EVIDENCE: VERIFIED** when the repacked/tampered build executes the protected path.

---

## 💥 Phase 3 — Impact & Chains

- Repackaged trojan clone redistributed → user runs attacker code (credential theft, ad fraud). The *impact* lives wherever the injected code reaches (chain to the API/cloud surface).
- Integrity check removed → other client-side protections (root check, pinning) can be stripped too → chain to [`Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md`](Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md).
- Trivial static analysis → faster recovery of client secrets → chain to [`Reverse-Engineering-and-Binary-Protections.md`](Reverse-Engineering-and-Binary-Protections.md). **Grade resilience as defense-in-depth; grade the realized impact where the code actually does harm.**

---

## 🌍 Real-World Incidents

Repackaged/trojanized clones of popular apps on third-party stores, and client-only integrity checks bypassed by hooking, are extensively documented; server-verified attestation (Play Integrity / App Attest) is the industry response, itself with documented bypass caveats. *(FACT: Likely as a class; cite the specific family/advisory and current attestation docs in a deliverable.)*

---

## 🧰 Tooling & Automation

`apktool`/`apksigner`/`jadx`, Frida/objection (hook integrity checks), MobSF (obfuscation/signing analysis), class/string analysis tools. *(FACT: tool flags and attestation APIs change across versions — confirm against current docs.)*

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Resilience findings are usually **not** scored as a standalone CVSS the way a memory-safety bug is — the weakness is "a protection is weaker than intended", and the *impact* is realized by what it enables.

- Report it as a **resilience gap against the app's threat model** and, where you need a number, score the **enabled outcome** (e.g. repackaged clone performing credential theft) with its own honest vector, not the "check was bypassable" in isolation.
- **Reasoning:** scoring "integrity check bypassable" as High on its own over-states it; the honest story is defense-in-depth reduced + the downstream impact. State both. *(FACT: confirm required CVSS version; v4.0 current.)*

---

## 🛡️ Remediation

- **Server-side build attestation / platform integrity** (Play Integrity, App Attest) verified by the backend — the only resilience control not running solely on attacker hardware (and still not infallible).
- **Signature/integrity verification** of the running app; respond to tampering (degrade/exit/report) — as defense-in-depth, layered, not a single removable check.
- **Anti-static-analysis** (R8/ProGuard obfuscation, string encryption, symbol stripping) to raise reversing cost — never to hide a shipped secret (remove the secret instead).
- **Scope honestly:** apply resilience to high-value apps; don't bolt it onto low-risk apps as theatre. Keep the real security decision server-side regardless.

---

## 📡 Detection & Logging (defender's view)

Server: verify platform-integrity tokens and app signing/build hashes on sensitive calls; detect clients failing attestation or presenting unexpected signatures; watch for clones calling the API from unofficial distribution. Client telemetry here is advisory (attacker controls the client).

---

## 🧩 Platform Notes

- **Android:** R8/ProGuard for obfuscation; APK signing scheme + `apksigner`; Play Integrity for server-verified integrity. Repackaging via `apktool`/re-sign is trivially available. *(FACT: confirm current Play Integrity verdict fields.)*
- **iOS:** code signing + App Attest/DeviceCheck; the closed distribution model raises the repackaging bar (vs sideloading contexts), but jailbroken/enterprise-cert paths exist. Note the asymmetry.

---

## 🧪 Build-a-Lab

A throwaway app with a client-only integrity check gating a feature and a plainly-readable secret string. Repackage it (decompile → strip the check → re-sign) and show it runs; hook the integrity boolean; show the unobfuscated strings. Then add server-verified attestation + layered integrity verification + obfuscation (and move the secret server-side), and show the repacked/hooked build is rejected server-side.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/repackaging-resilience/`](labs/repackaging-resilience/)** — an integrity evaluator shows a re-signed/repackaged build passing a client-only check (and running the protected path); fixed = server-verified attestation + signature/integrity verification, with obfuscation graded explicitly as defense-in-depth. Dummy `CANARY-7F3A`, non-weaponized.

> Your own throwaway app only. The offline lab models the integrity/attestation decision; the README gives the real `apktool`/`apksigner`/Frida proof steps.

---

## ✅ Tester's Checklist

```
[ ] Confirmed whether the app is IN SCOPE for resilience (high-value / threat model)
[ ] Repackaged + re-signed YOUR OWN app; confirmed it runs (no signature/integrity check)
[ ] Hooked any client-only integrity/tamper check
[ ] Assessed obfuscation / symbol stripping / string encryption
[ ] Checked for server-verified attestation (Play Integrity / App Attest)
[ ] Graded as DEFENSE-IN-DEPTH; scored the ENABLED outcome, not the bypass in isolation
[ ] Mapped to MASVS-RESILIENCE (R-1/2/3) and (verified) Mobile Top 10 category; noted scoping
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — repackaging, client-only integrity bypass, and trivial static analysis are well-documented resilience weaknesses; cite the specific family/advisory in a deliverable.
- **FACT: Verify per target** — attestation verdict fields, signing schemes, and obfuscation tool behavior are version-gated; confirm against current docs.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — VERIFIED when a repacked/tampered build runs the protected path; **grade resilience as defense-in-depth** and score the enabled outcome, not the bypass alone. **Scope matters — don't over-report on a low-value app.**

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-RESILIENCE (R-1 platform integrity, R-2 anti-tamper, R-3 anti-static-analysis) (mas.owasp.org).
- OWASP MASTG v2.0.0 — resilience / anti-tamper / anti-static-analysis test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M7 Insufficient Binary Protections, M8 Security Misconfiguration.
- Android Developers — Play Integrity API, APK signing, R8/ProGuard.
- Apple — App Attest / DeviceCheck, code signing.
- MITRE ATT&CK for Mobile — repackaged application / code manipulation (map technique ID).
