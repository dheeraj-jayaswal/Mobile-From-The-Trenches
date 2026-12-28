#!/usr/bin/env python3
"""
✅ FIXED UI-trust model — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

Fixes:
  - filterTouchesWhenObscured: taps received while an overlay obscures the window are DROPPED,
  - overlay detection: refuse the sensitive action while an untrusted overlay is present,
  - high-value actions require an out-of-band / hardware-bound confirmation (biometric-released key or a
    server step) — a synthesized a11y tap cannot satisfy it, and
  - the on-screen secret is minimized in the accessibility tree.

Run:  python3 fixed_app.py
See ../../Overlay-Tapjacking-and-Accessibility-Abuse.md.
"""

ACTION = "CANARY-7F3A-approve-transfer"


def hardware_confirm(real_user_biometric):
    # Only a genuine biometric releases the confirmation; an a11y tap can't produce it.
    return real_user_biometric


def deliver_tap(obscured_by_overlay, source, real_user_biometric=False):
    filter_when_obscured = True
    if obscured_by_overlay and filter_when_obscured:
        return {"approved": False, "via": "obscured-tap-dropped", "action": None}
    # high-value action: require hardware confirm regardless of what tapped
    if not hardware_confirm(real_user_biometric):
        return {"approved": False, "via": f"{source}-without-hardware-confirm", "action": None}
    return {"approved": True, "via": f"{source}+hardware-confirm", "action": ACTION}


def a11y_can_read_screen():
    minimized_in_a11y_tree = True
    return not minimized_in_a11y_tree


if __name__ == "__main__":
    print(f"[1] tapjacking (obscured tap): {deliver_tap(obscured_by_overlay=True, source='human')}")
    print(f"[2] a11y automation, no biometric: {deliver_tap(False, 'a11y_automation', real_user_biometric=False)}")
    print(f"[3] genuine human + biometric: {deliver_tap(False, 'human', real_user_biometric=True)}")
    print(f"[4] a11y can scrape on-screen secret? {a11y_can_read_screen()}")
    print("\n[=] Obscured taps dropped, a11y automation can't satisfy the hardware confirm, secret kept out")
    print("    of the a11y tree → CANARY-7F3A transfer needs a real human + biometric. Closed.")
