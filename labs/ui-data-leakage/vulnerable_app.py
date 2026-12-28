#!/usr/bin/env python3
"""
❌ VULNERABLE UI data handling — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

UI & LOCAL DATA LEAKAGE. A deterministic evaluator over UI-layer events that models the leaks an app
gets "for free" by not opting out: copying a secret to the general clipboard, not blanking the
task-switcher snapshot of a secret screen, allowing screenshots of a secret, and a sensitive field with
no secure entry.

See ../../UI-and-Local-Data-Leakage.md.  Run:  python3 vulnerable_app.py
"""

SECRET = "CANARY-7F3A-token"

# UI-layer configuration (the app's choices)
STATE = {
    "clipboard": {"value": SECRET, "sensitive_flag": False, "expiry_s": None},  # BUG: secret, no flag/expiry
    "screen_flag_secure": False,     # BUG: screenshots + snapshot allowed
    "snapshot_blanked_on_bg": False, # BUG: task-switcher snapshot shows the secret
    "field_secure_entry": False,     # BUG: sensitive field not secure-entry
    "third_party_keyboard_allowed": True,  # BUG: IME can capture keystrokes
}


def clipboard_readable_by_other_app():
    c = STATE["clipboard"]
    return c["value"] if not c["sensitive_flag"] else "<marked sensitive>"


def snapshot_leaks():
    return (not STATE["screen_flag_secure"]) and (not STATE["snapshot_blanked_on_bg"])


def screenshot_allowed():
    return not STATE["screen_flag_secure"]


def findings():
    f = []
    if clipboard_readable_by_other_app() == SECRET: f.append("clipboard: secret readable by any app")
    if snapshot_leaks(): f.append("task snapshot: secret cached/visible in recents")
    if screenshot_allowed(): f.append("screenshot/recording: secret capturable (no FLAG_SECURE)")
    if not STATE["field_secure_entry"]: f.append("input field: no secure entry")
    if STATE["third_party_keyboard_allowed"]: f.append("keyboard: 3rd-party IME may capture keystrokes")
    return f


if __name__ == "__main__":
    print(f"[*] another app reads the clipboard → {clipboard_readable_by_other_app()}")
    print("[*] UI-leak findings:")
    for x in findings():
        print(f"    - {x}")
    print(f"\n[=] EVIDENCE: VERIFIED (lab) — {len(findings())} UI-layer leaks expose CANARY-7F3A outside the")
    print("    app despite any at-rest/in-transit protection. These are opt-out defaults the app skipped.")
