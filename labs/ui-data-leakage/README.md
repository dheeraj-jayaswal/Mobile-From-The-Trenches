# Lab: UI-Layer Leakage (clipboard / snapshot / screenshot / keyboard) → Opt-Out Fix

Backs **[UI-and-Local-Data-Leakage.md](../../UI-and-Local-Data-Leakage.md)**.
An evaluator over UI-layer events flags the leaks an app gets by *not opting out*: a secret on the
general clipboard, an unblanked task-switcher snapshot, a screenshot-able secret screen, and a sensitive
field without secure entry. The fix applies the opt-outs (`FLAG_SECURE`, snapshot blanking, sensitive
clipboard + expiry, secure entry).

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy token `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ secret on clipboard + unblanked snapshot + screenshot-able + insecure field |
| `fixed_app.py` | ✅ no clipboard secret, `FLAG_SECURE` + blanked snapshot, secure entry |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # lists UI-layer leaks of CANARY-7F3A
python3 fixed_app.py        # reports no leak
```

## Prove it for real (your own app + your own test device)

```bash
# Clipboard read by a co-app after the app copies a secret
adb shell service call clipboard 2     # or a trivial throwaway reader app
# Task snapshot: show the secret screen, press Home, inspect recents + pull the snapshot cache
# Screenshot the secret screen — if it isn't blank, FLAG_SECURE is missing
# iOS: background on a secret screen, inspect the app-switcher snapshot
# => secret recovered outside the app = EVIDENCE: VERIFIED (lab).
```

Then add `FLAG_SECURE` / snapshot blanking on `applicationWillResignActive`, keep secrets off the general
clipboard (or mark sensitive + expiry), set `isSecureTextEntry`, disable predictive text, and re-test.

## Grades

- **EVIDENCE:** VERIFIED in the lab (leaks flagged pre-fix; none post-fix).
- **FACT:** snapshot cache paths, clipboard sensitivity flags, and secure-entry effects are version-gated —
  **Verify per target**. Severity swings on what the secret unlocks — score the realized outcome with
  **CVSS v4.0**, not the clipboard read in isolation. ATT&CK ID / Mobile Top 10 M-number **Unverified** as written.
