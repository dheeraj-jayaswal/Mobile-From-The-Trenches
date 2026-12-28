# Lab: Decisional Biometrics → Hook Bypass → Crypto-Bound Fix

Backs **[Authentication-Authorization-and-Biometrics.md](../../Authentication-Authorization-and-Biometrics.md)**.
Shows the single most common mobile biometric mistake: gating a secret on a **success boolean** instead
of binding it to a **biometric-released key**. The vulnerable version is unlocked by forcing the
callback; the fixed version binds the secret to a hardware key (`CryptoObject` / `SecAccessControl`)
that a forced callback never produces.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy secret `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_auth.py` | ❌ returns the secret on a boolean "success" — forceable via a hook |
| `fixed_auth.py` | ✅ secret wrapped by a biometric-released hardware key — nothing to spoof |

## Run it (offline stand-in)

```bash
python3 vulnerable_auth.py   # hooked=True returns CANARY-7F3A with no real biometric
python3 fixed_auth.py        # forced callback yields no key → no decrypt
```

## Prove it for real (your own app + your own test device)

```bash
# Force a biometric success callback with Frida on your throwaway app (illustrative)
frida -U -f com.example.lab -l force_success.js
# force_success.js hooks the app's onAuthenticationSucceeded/evaluatePolicy callback and invokes it.
# => decisional gate: secret revealed.  EVIDENCE: VERIFIED (lab).
```

Then rebuild using a `BiometricPrompt.CryptoObject` (Android) / `SecAccessControlCreateWithFlags` +
`kSecAccessControlBiometryCurrentSet` (iOS) so the key — not a boolean — is what the biometric releases,
and confirm the hook no longer yields usable data.

## Grades

- **EVIDENCE:** VERIFIED in the lab (forced success unlocks the decisional version; the crypto-bound
  version does not decrypt without a real match).
- **FACT:** the exact Keystore/Keychain flag names and their current semantics are **Likely** as written —
  confirm `kSecAccessControlBiometryCurrentSet` vs `...BiometryAny` and the Android `setUserAuthenticationRequired`
  key-validity options against current platform docs before putting them in a report.
