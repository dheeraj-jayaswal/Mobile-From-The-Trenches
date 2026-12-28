#!/usr/bin/env python3
"""
✅ FIXED push handling — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

Fixes:
  (1) minimal payload — no secret in the notification; sensitive content hidden on the lock screen and
      fetched only after an authenticated open,
  (2) any action named by a payload is AUTHORIZED + VALIDATED server-side when the app acts (the payload
      is untrusted input, never an authorizer),
  (3) the registration token is treated as a routing id — not logged, not sent to third parties, and
  (4) the FCM/APNs provider credential stays server-side (absent from the client).

Run:  python3 fixed_app.py
See ../../Push-Notifications-and-FCM-APNs-Abuse.md.
"""

# minimal payload: a reference, not the secret; no action trusted from the payload
PUSH = {"type": "notification", "title": "New code available", "body": "Open the app to view",
        "lock_screen_visible": False, "ref": "msg-123"}

EMBEDDED_PROVIDER_KEY = None   # stays server-side


def lock_screen_leak(push):
    return push.get("body") if push.get("lock_screen_visible") else "<hidden>"


def server_authorizes(action, authenticated_session):
    # the server is the gate; the payload cannot authorize anything
    return bool(authenticated_session) and action in {"approve_transfer"} and authenticated_session["mfa"]


def handle_action(push, authenticated_session=None):
    action = push.get("action")   # fixed payload carries none; even if present, re-checked server-side
    if action and server_authorizes(action, authenticated_session):
        return {"performed": action, "server_authorized": True}
    return {"performed": None, "server_authorized": False}


def token_flow():
    return {"logged": False, "sent_to_3p": None}


if __name__ == "__main__":
    print(f"[1] lock-screen shows: {lock_screen_leak(PUSH)}")
    print(f"[2] payload-driven action (no trusted field): {handle_action(PUSH)}")
    print(f"[3] token flow: {token_flow()}")
    print(f"[4] embedded provider key present: {EMBEDDED_PROVIDER_KEY or 'none (server-side)'}")
    print("\n[=] No secret on the lock screen, no action without server authorization, token kept as a")
    print("    routing id, provider key server-side → push channel can't leak or drive actions. Closed.")
