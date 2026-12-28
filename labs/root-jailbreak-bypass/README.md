# Lab: Client Root Check → Hook Bypass → Server Attestation Fix

Backs **[Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md](../../Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md)**.
The defining mobile anti-pattern: making a security decision on a **client-side boolean**. The
vulnerable app blocks on `isCompromised()`; a Frida hook flips it and the protected action runs. The fix
moves the decision server-side via a verifiable attestation (Play Integrity / App Attest) — a hooked
client can't mint a token the server accepts.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy action `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ client-only root/jailbreak gate — hook returns False → action runs |
| `fixed_app.py` | ✅ server-verified attestation is the gate; client check is telemetry only |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # hooked=True → CANARY-7F3A action proceeds on a "rooted" device
python3 fixed_app.py        # hooked client denied; only a server-verified attestation authorizes
```

## Prove it for real (your own app + your own test device)

```bash
# Hook the root/jailbreak check on your throwaway app (illustrative)
frida -U -f com.example.lab -l defeat_rootcheck.js
# defeat_rootcheck.js overrides isDeviceRooted()/jailbroken() to return false.
# => client-only gate: protected flow proceeds. EVIDENCE: VERIFIED (lab).
```

Then require a server-verified **Play Integrity** (Android) / **App Attest + DeviceCheck** (iOS) token for
the sensitive action and confirm the hooked client is now refused server-side.

## Grades

- **EVIDENCE:** VERIFIED in the lab (client gate bypassed; server-attested gate holds).
- **FACT:** attestation **raises the bar but is not unbreakable** — treat "attestation fully stops a
  determined attacker" as **THEORETICAL**; real-world bypasses and emulator/hardware caveats exist.
  Verify current Play Integrity verdict fields and App Attest flow against the current vendor docs
  before citing them — **Unverified** as written. No ATT&CK ID asserted.
