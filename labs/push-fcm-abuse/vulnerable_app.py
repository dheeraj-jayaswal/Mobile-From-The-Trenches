#!/usr/bin/env python3
"""
❌ VULNERABLE push handling — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

PUSH / FCM / APNs ABUSE. A deterministic push-handler + token-flow evaluator. The app:
  (1) shows sensitive content on the lock screen,
  (2) acts on a payload 'action' field with NO server-side authorization (payload treated as trusted),
  (3) logs/egresses the registration token (routing id treated carelessly), and
  (4) embeds the FCM provider key in the client.

See ../../Push-Notifications-and-FCM-APNs-Abuse.md.  Run:  python3 vulnerable_app.py
"""

OTP = "CANARY-7F3A-otp"
FCM_SERVER_KEY = "CANARY-7F3A-fcm-serverkey"   # BUG: provider key embedded in the app

# an attacker-supplied data payload (they obtained a token + a way to send)
PUSH = {"type": "data", "title": "Your code", "body": OTP,
        "lock_screen_visible": True,           # BUG: secret on lock screen
        "action": "approve_transfer", "deep_link": "myapp://open?url=https://evil.example"}


def lock_screen_leak(push):
    return push["body"] if push.get("lock_screen_visible") else "<hidden>"


def handle_action(push):
    # BUG: acts on the payload field with no server re-check / authorization
    if push.get("action"):
        return {"performed": push["action"], "server_authorized": False}
    return {"performed": None}


def token_flow():
    # BUG: token logged and sent to a third party
    return {"logged": True, "sent_to_3p": "analytics.thirdparty.example"}


if __name__ == "__main__":
    print(f"[1] lock-screen shows: {lock_screen_leak(PUSH)}")
    print(f"[2] payload-driven action: {handle_action(PUSH)}")
    print(f"[3] token flow: {token_flow()}")
    print(f"[4] embedded provider key present: {FCM_SERVER_KEY}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — OTP CANARY-7F3A leaks on the lock screen, a payload field")
    print("    performs 'approve_transfer' unauthorized, the token leaks, and the FCM key ships in the app.")
