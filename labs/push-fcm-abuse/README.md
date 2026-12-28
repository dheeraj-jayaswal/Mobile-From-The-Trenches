# Lab: Push/FCM Abuse (lock-screen leak + payload action + token/key) → Minimal-Payload + Server-Authz Fix

Backs **[Push-Notifications-and-FCM-APNs-Abuse.md](../../Push-Notifications-and-FCM-APNs-Abuse.md)**.
The push channel treated carelessly: a secret on the lock screen, a payload `action` field performed
with no server authorization, a leaked registration token, and an embedded provider key. The fix uses
minimal payloads, server-side authorization for any action, and token/key hygiene.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy values `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ OTP on lock screen + payload-driven action + token leak + embedded FCM key |
| `fixed_app.py` | ✅ minimal payload + server-authorized actions + token hygiene + key server-side |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # OTP leaks, 'approve_transfer' runs unauthorized, token+key exposed
python3 fixed_app.py        # nothing on lock screen, no action without server authz, no key in app
```

## Prove it for real (your own app + your own FCM/APNs project + your own device)

```bash
# Observe the registration token and where it goes
adb logcat | grep -i token            # + a proxy to see egress to third parties
# From YOUR FCM project, send a DATA payload to YOUR device and watch the handler:
#   does a payload field drive a deep link / action with no server round-trip?
# Show a sensitive notification and check the lock screen + notification history.
# => payload drives an action / secret on lock screen = EVIDENCE: VERIFIED (lab).
```

Then strip secrets from payloads, hide sensitive content on the lock screen, require server-side
authorization for any action the app takes, stop logging/sharing the token, and keep the provider key
server-side.

## Grades

- **EVIDENCE:** VERIFIED in the lab (leak + unauthorized action pre-fix; blocked post-fix).
- **FACT:** FCM/APNs payload semantics, channel/visibility settings, and silent-push behavior are
  version/platform-gated — **Verify per target**. When scoring with **CVSS v4.0**, AV:N is defensible
  (push is network-delivered) but **always state the sending precondition** (valid token + a way to send,
  e.g. a leaked provider key). ATT&CK ID / Mobile Top 10 M-number **Unverified** as written.
