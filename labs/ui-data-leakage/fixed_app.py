#!/usr/bin/env python3
"""
✅ FIXED UI data handling — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

Fixes (opt-outs the app now makes):
  - no secret on the general clipboard (prefer tap-to-fill); if copied, marked sensitive + short expiry,
  - FLAG_SECURE on sensitive windows (blocks screenshots/recording AND the task snapshot),
  - the backgrounding snapshot is blanked,
  - sensitive fields use secure entry and disable predictive text / restrict 3rd-party keyboards.

The same evaluator now reports no UI-layer leak of the secret.

Run:  python3 fixed_app.py
See ../../UI-and-Local-Data-Leakage.md.
"""

SECRET = "CANARY-7F3A-token"

STATE = {
    "clipboard": {"value": None, "sensitive_flag": True, "expiry_s": 30},  # no secret on clipboard
    "screen_flag_secure": True,
    "snapshot_blanked_on_bg": True,
    "field_secure_entry": True,
    "third_party_keyboard_allowed": False,
}


def clipboard_readable_by_other_app():
    c = STATE["clipboard"]
    if c["value"] is None:
        return "<nothing copied>"
    return c["value"] if not c["sensitive_flag"] else "<marked sensitive, expires>"


def snapshot_leaks():
    return (not STATE["screen_flag_secure"]) and (not STATE["snapshot_blanked_on_bg"])


def screenshot_allowed():
    return not STATE["screen_flag_secure"]


def findings():
    f = []
    if clipboard_readable_by_other_app() == SECRET: f.append("clipboard leak")
    if snapshot_leaks(): f.append("snapshot leak")
    if screenshot_allowed(): f.append("screenshot leak")
    if not STATE["field_secure_entry"]: f.append("insecure field")
    if STATE["third_party_keyboard_allowed"]: f.append("keyboard capture")
    return f


if __name__ == "__main__":
    print(f"[*] another app reads the clipboard → {clipboard_readable_by_other_app()}")
    print(f"[*] UI-leak findings: {findings() or 'none'}")
    print("\n[=] Secret kept off the clipboard, FLAG_SECURE + blanked snapshot, secure entry, restricted")
    print("    keyboard → no UI-layer leak of CANARY-7F3A. Opt-out defaults now opted out. Closed.")
