# Lab: Over-Permission + Undeclared Egress → Minimize + Consent-Gate Fix

Backs **[Privacy-Permissions-and-Data-Collection.md](../../Privacy-Permissions-and-Data-Collection.md)**.
An evaluator over a manifest + an egress list flags three privacy issues: dangerous permissions with no
feature behind them, identifiers/PII sent to third-party hosts not disclosed in the privacy policy, and
collection **before** any consent gate. The fix minimizes permissions, removes undisclosed egress, and
gates non-essential collection on consent.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no network. Synthetic manifest/egress data.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ 3 unused dangerous perms + PII to undisclosed hosts + pre-consent collection |
| `fixed_app.py` | ✅ minimized perms + no undisclosed egress + consent gate |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # lists over-permissions, undeclared egress, pre-consent leakage
python3 fixed_app.py        # all three report clean
```

## Prove it for real (your own app + your own test device)

```bash
# Declared permissions
aapt dump permissions app-release.apk          # or: aapt2 dump permissions
# Observe actual egress on your test device through an intercepting proxy
#   (Burp/mitmproxy) and diff destinations + fields against the privacy policy.
# iOS: review the Privacy Manifest (PrivacyInfo.xcprivacy) + required-reason APIs.
# => permissions with no feature + PII to undisclosed third parties = EVIDENCE: VERIFIED (lab).
```

Then remove unused permissions, strip third-party PII egress (or disclose + consent-gate it), and move
all non-essential collection behind an explicit consent gate.

## Grades

- **EVIDENCE:** VERIFIED in the lab (the evaluator deterministically flags the three classes).
- **FACT — jurisdiction matters:** which law applies and what it requires is **Unverified** until the
  **specific regime per jurisdiction** is confirmed (e.g. GDPR/ePrivacy in the EU/EEA, plus platform
  policy such as Google Play Data Safety / Apple Privacy Nutrition Labels). **No default jurisdiction** —
  confirm per engagement, and note that privacy/regulatory conclusions should be reviewed by a qualified
  professional. This lab is not legal advice.
