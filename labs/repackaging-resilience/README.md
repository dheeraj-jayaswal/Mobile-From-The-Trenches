# Lab: Repackaging + Client-Only Integrity → Server-Attested Resilience Fix

Backs **[Repackaging-Anti-Tamper-and-Resilience.md](../../Repackaging-Anti-Tamper-and-Resilience.md)**.
A re-signed, repackaged clone with a hooked client-only integrity boolean runs the protected path,
because there's no signature check and no server attestation. The fix makes a **server-verified
attestation** (Play Integrity / App Attest) + signing/build-hash check the real gate; client checks and
obfuscation remain as defense-in-depth only.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy feature `CANARY-7F3A`. Repackage only apps you own.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ client-only integrity boolean + no signature check + no attestation |
| `fixed_app.py` | ✅ server-verified attestation + signing/build-hash gate; obfuscation = defense-in-depth |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # re-signed + hooked clone runs CANARY-7F3A-premium-path
python3 fixed_app.py        # clone fails server attestation → refused; genuine build runs
```

## Prove it for real (your own app only)

```bash
apktool d app-release.apk -o out/ && apktool b out/ -o repacked.apk   # modify a resource/strip a check
apksigner sign --ks debug.keystore repacked.apk                        # re-sign with your own key
# install repacked.apk on YOUR device → if it runs, there is no signature/integrity enforcement
# hook the client integrity boolean with Frida and confirm it flips
# => repacked/tampered build runs the protected path = EVIDENCE: VERIFIED (lab).
```

Then add server-verified Play Integrity / App Attest + signing/build-hash verification on sensitive
calls, keep client checks as layers, add R8/ProGuard obfuscation (and move any secret server-side), and
confirm the repacked/hooked build is refused server-side.

## Grades

- **EVIDENCE:** VERIFIED in the lab (clone runs pre-fix; refused post-fix).
- **Grade as DEFENSE-IN-DEPTH.** Don't score "integrity check bypassable" as High in isolation — score
  the **enabled outcome** (e.g. trojanized clone performing credential theft) with its own vector.
  Obfuscation alone is **THEORETICAL** as a control — it delays, it doesn't prevent.
- **Scope matters:** MASVS-RESILIENCE is **scoped only for high-value / sophisticated-threat-model apps**
  — don't over-report it on a low-risk app. ATT&CK ID / Mobile Top 10 M-number **Unverified** as written.
