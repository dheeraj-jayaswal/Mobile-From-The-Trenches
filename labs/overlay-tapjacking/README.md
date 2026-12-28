# Lab: Tapjacking + Accessibility Automation → Obscured-Touch + Hardware-Confirm Fix

Backs **[Overlay-Tapjacking-and-Accessibility-Abuse.md](../../Overlay-Tapjacking-and-Accessibility-Abuse.md)**.
A tap-router + a11y simulator for a sensitive "approve transfer" action: the vulnerable app accepts an
**obscured** tap (tapjacking) and treats a **synthesized a11y tap** as a genuine approval, with no
out-of-band confirmation. The fix drops obscured touches, detects overlays, and requires a hardware-bound
confirmation an a11y tap can't satisfy.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy action `CANARY-7F3A`. Primarily an **Android** surface.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ no obscured-touch filtering + a11y tap = human + no hardware confirm |
| `fixed_app.py` | ✅ `filterTouchesWhenObscured` + overlay detection + biometric/server confirm |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # obscured tap + a11y automation both approve CANARY-7F3A
python3 fixed_app.py        # obscured tap dropped; a11y can't satisfy the hardware confirm
```

## Prove it for real (your own apps + your own test device)

1. Write a throwaway overlay app (`SYSTEM_ALERT_WINDOW`) that draws a transparent view over the target's
   approve button; confirm the tap still lands (no `filterTouchesWhenObscured`).
2. Write a throwaway Accessibility Service (enable it yourself in Settings) that reads the target's screen
   text and dispatches a tap on approve; confirm auto-approval + on-screen scrape.
3. `adb shell settings get secure enabled_accessibility_services` to inventory enabled services.
   **EVIDENCE: VERIFIED** when the action is driven without a genuine human tap.

Then set `filterTouchesWhenObscured`, detect overlays during sensitive input, and require a
biometric-bound / server confirmation for high-value actions; re-test.

## Grades

- **EVIDENCE:** VERIFIED in the lab (both primitives drive the action pre-fix; both fail post-fix).
- **FACT:** overlay/a11y restrictions and obscured-touch behavior are version- and Play-policy-gated —
  **Verify per target**. This is primarily an **Android** surface; note the iOS asymmetry. ATT&CK ID /
  Mobile Top 10 M-number **Unverified** as written. Score with honest **CVSS v4.0** AV:L / AT:P / UI:P.
