#!/usr/bin/env python3
"""
✅ FIXED privacy posture — LAB ONLY. Pure Python 3 stdlib, no device, no network.

Fixes:
  - data minimization: only permissions tied to a real feature are requested,
  - no PII/identifier egress to undisclosed third parties, and
  - a consent gate before any non-essential collection (nothing leaves pre-consent except
    essential first-party telemetry the policy discloses).

The same evaluator now reports no over-permission, no undeclared egress, and no pre-consent leakage.

Run:  python3 fixed_app.py
See ../../Privacy-Permissions-and-Data-Collection.md.
"""

REQUESTED_PERMISSIONS = {
    "CAMERA": "profile_photo",             # only the permission an actual feature needs
}

# minimized, disclosed, and consent-gated
EGRESS = [
    ("crash_stack", "crash.firstparty.example", False),   # essential, first-party, disclosed
]

DISCLOSED_HOSTS = {"crash.firstparty.example"}


def over_permissions():
    return [p for p, feat in REQUESTED_PERMISSIONS.items() if feat is None]


def undeclared_egress():
    return [(f, h, pre) for (f, h, pre) in EGRESS if h not in DISCLOSED_HOSTS]


def pre_consent_egress():
    # non-essential collection is gated; essential first-party telemetry is disclosed in policy
    return [(f, h) for (f, h, pre) in EGRESS if pre]


if __name__ == "__main__":
    print(f"[*] over-requested permissions: {over_permissions() or 'none'}")
    print(f"[*] egress to undisclosed hosts: {undeclared_egress() or 'none'}")
    print(f"[*] data sent before consent:    {pre_consent_egress() or 'none'}")
    print("\n[=] Minimized permissions, no undisclosed third-party egress, consent gate before non-")
    print("    essential collection → privacy posture closed. Map retained data flows to the applicable")
    print("    regime per jurisdiction and have a qualified reviewer confirm. Closed.")
