#!/usr/bin/env python3
"""
❌ VULNERABLE privacy posture — LAB ONLY. Pure Python 3 stdlib, no device, no network.

PRIVACY / PERMISSIONS / DATA COLLECTION. A deterministic evaluator over a manifest + an egress list:
  - the app requests dangerous permissions not tied to any declared feature (over-permission), and
  - it sends identifiers/PII to third-party endpoints that are NOT disclosed in its privacy policy
    (undeclared egress), some before any consent gate.

See ../../Privacy-Permissions-and-Data-Collection.md.  Run:  python3 vulnerable_app.py
"""

# permission -> the feature that would justify it (None = no feature uses it)
REQUESTED_PERMISSIONS = {
    "ACCESS_FINE_LOCATION": None,          # BUG: no location feature in the app
    "READ_CONTACTS": None,                 # BUG: not used by any feature
    "CAMERA": "profile_photo",             # justified
    "RECORD_AUDIO": None,                  # BUG: no audio feature
}

# data egress events: (field, destination_host, before_consent)
EGRESS = [
    ("advertising_id", "ads.thirdparty.example", True),    # BUG: PII-ish id, 3rd party, pre-consent
    ("precise_location", "analytics.thirdparty.example", True),  # BUG: undeclared + pre-consent
    ("crash_stack", "crash.firstparty.example", False),    # first-party, post-consent (ok-ish)
    ("contact_list", "ads.thirdparty.example", True),      # BUG: sensitive, undeclared, pre-consent
]

# hosts disclosed in the privacy policy
DISCLOSED_HOSTS = {"crash.firstparty.example"}


def over_permissions():
    return [p for p, feat in REQUESTED_PERMISSIONS.items() if feat is None]


def undeclared_egress():
    return [(f, h, pre) for (f, h, pre) in EGRESS if h not in DISCLOSED_HOSTS]


def pre_consent_egress():
    return [(f, h) for (f, h, pre) in EGRESS if pre]


if __name__ == "__main__":
    print(f"[*] over-requested permissions (no feature uses them): {over_permissions()}")
    print(f"[*] egress to undisclosed hosts:")
    for f, h, pre in undeclared_egress():
        print(f"    {f} -> {h} (before consent: {pre})")
    print(f"[*] data sent BEFORE any consent gate: {pre_consent_egress()}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — 3 dangerous perms with no feature, PII to undisclosed 3rd")
    print("    parties, and collection before consent. A privacy/regulatory finding (map to the")
    print("    applicable law per jurisdiction — FACT: Unverified until the specific regime is confirmed).")
