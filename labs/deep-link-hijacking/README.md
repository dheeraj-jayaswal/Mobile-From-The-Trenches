# Lab: Deep-Link / Scheme Hijacking → Code Theft + WebView Redirect → Verified-Link Fix

Backs **[Deep-Links-and-URL-Scheme-Hijacking.md](../../Deep-Links-and-URL-Scheme-Hijacking.md)**.
Two link issues: an **unverified custom scheme** lets a co-installed app intercept an OAuth redirect
(steal the `code`), and a **trusted `?url=` parameter** drives a WebView to attacker content. The fix
uses verified App/Universal Links, a system auth session + PKCE instead of a scheme `redirect_uri`, and
a first-party parameter allow-list.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy code `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ custom scheme intercepted → OAuth code stolen; `url=` → WebView open redirect |
| `fixed_app.py` | ✅ verified https links + system auth session + parameter allow-list |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # attacker-app receives CANARY-7F3A; url= loads evil content
python3 fixed_app.py        # verified link can't be hijacked; attacker url= refused
```

## Prove it for real (your own apps + your own test device)

```bash
# Fire a deep link as an unprivileged caller
adb shell am start -a android.intent.action.VIEW -d "myapp://oauth?code=CANARY-7F3A"
xcrun simctl openurl booted "myapp://open?url=https://evil.example/inject"   # iOS Simulator
# Register a SECOND throwaway app with the same custom scheme → observe interception.
# Fetch the association files and confirm they match the app:
curl -s https://app.example.com/.well-known/assetlinks.json
curl -s https://app.example.com/.well-known/apple-app-site-association
# => interception + parameter-to-sink = EVIDENCE: VERIFIED (lab).
```

Then switch sensitive flows to App Links / Universal Links, move OAuth to Custom Tabs /
`ASWebAuthenticationSession` with PKCE (no custom-scheme `redirect_uri`), allow-list link parameters,
and confirm the second app can no longer win the link.

## Grades

- **EVIDENCE:** VERIFIED in the lab (interception + redirect pre-fix; blocked post-fix).
- **FACT:** App/Universal Link verification is config/version-gated — **Verify per target**. Specific
  ATT&CK ID / Mobile Top 10 M-number **Unverified** as written. Score the realized chain (e.g. OAuth code
  → account takeover) with **CVSS v4.0** using honest AV:L / AT:P / UI:P, not AV:N.
