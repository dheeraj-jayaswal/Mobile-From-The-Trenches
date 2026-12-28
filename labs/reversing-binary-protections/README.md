# Lab: Decompile → Recover Client Secret → Server-Side Fix

Backs **[Reverse-Engineering-and-Binary-Protections.md](../../Reverse-Engineering-and-Binary-Protections.md)**.
A decompile-and-grep stand-in: the vulnerable app embeds an API signing key as a client-side constant
(smali, resources, native lib), recoverable in seconds. The fix removes the secret from the client
entirely (server-side minting + short-lived runtime token) and treats obfuscation/anti-tamper as
defense-in-depth, not the control.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy secret `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ signing key embedded in 4 client artifacts → recovered by the scanner |
| `fixed_app.py` | ✅ no client secret; server-side minting + stripped/obfuscated binary |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # recovers CANARY-7F3A from smali / config.json / native lib
python3 fixed_app.py        # scanner finds no durable secret
```

## Prove it for real (your own app)

```bash
apktool d app-release.apk -o out/           # unpack resources + smali
strings out/lib/arm64-v8a/libnative.so | grep -i canary
grep -rniE 'CANARY-[0-9a-f]{4}-' out/        # smali, strings.xml, assets, config
# Jadx for readable Java:  jadx -d jadx-out app-release.apk
# => a client-side secret is recoverable. EVIDENCE: VERIFIED (lab).
```

Then move minting server-side, ship only a short-lived token fetched at runtime, enable R8/ProGuard
(`-dontobfuscate` off), strip native symbols, and re-run the grep — no durable secret should remain.

## Grades

- **EVIDENCE:** VERIFIED in the lab (secret recovered pre-fix; absent post-fix). Treat **"obfuscation
  alone makes the app safe"** as **THEORETICAL** — it raises attacker cost, it does not remove a shipped secret.
- **FACT:** specific tool flags (`apktool`, `jadx`, R8 keep-rules) change across versions — **Unverified**
  as written; validate against the current tool docs for the versions you use.
