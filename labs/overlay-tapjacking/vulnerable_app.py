#!/usr/bin/env python3
"""
❌ VULNERABLE UI-trust model — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

OVERLAY / TAPJACKING / ACCESSIBILITY ABUSE. A deterministic tap-router + a11y simulator for a sensitive
"approve transfer" action. The app:
  - does NOT filter touches received while obscured (tapjacking succeeds), and
  - treats any dispatched tap as a genuine human approval (an Accessibility automation can drive it),
with no out-of-band / hardware-bound confirmation.

See ../../Overlay-Tapjacking-and-Accessibility-Abuse.md.  Run:  python3 vulnerable_app.py
"""

ACTION = "CANARY-7F3A-approve-transfer"


def deliver_tap(obscured_by_overlay, source):
    """Model the app's touch handling. source in {'human','a11y_automation'}."""
    filter_when_obscured = False          # BUG: obscured taps are NOT dropped
    requires_hardware_confirm = False     # BUG: no biometric/server confirm for the action

    if obscured_by_overlay and not filter_when_obscured:
        # tapjacking: the user aimed elsewhere but the tap lands on approve
        return {"approved": True, "via": "tapjacked-overlay", "action": ACTION}
    if source == "a11y_automation" and not requires_hardware_confirm:
        # accessibility service synthesizes the tap; app can't tell it from a human
        return {"approved": True, "via": "a11y-automation", "action": ACTION}
    return {"approved": source == "human", "via": source, "action": ACTION if source == "human" else None}


def a11y_can_read_screen():
    minimized_in_a11y_tree = False        # BUG: on-screen secret exposed to the a11y tree
    return not minimized_in_a11y_tree


if __name__ == "__main__":
    print(f"[1] tapjacking (obscured tap): {deliver_tap(obscured_by_overlay=True, source='human')}")
    print(f"[2] a11y automation taps approve: {deliver_tap(obscured_by_overlay=False, source='a11y_automation')}")
    print(f"[3] a11y can scrape on-screen secret? {a11y_can_read_screen()}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — obscured taps approve the action, an a11y service auto-approves")
    print("    and scrapes the screen; CANARY-7F3A transfer is driven without a genuine human tap.")
