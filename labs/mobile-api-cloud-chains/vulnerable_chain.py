#!/usr/bin/env python3
"""
❌ VULNERABLE mobile→API→cloud chain — LAB ONLY. Pure Python 3 stdlib, no device, no network.

MOBILE-TO-API-TO-CLOUD CHAINS. A self-contained walk showing how three "medium" issues compose into a
high-impact chain — the pattern that matters most in mobile engagements:

  (1) client-side pinning/check is stripped on the attacker's device  -> they see + replay the API,
  (2) the API has BOLA (object fetched by id with no ownership check) -> read other users' objects,
  (3) one object holds a cloud token with no scoping                  -> pivot into cloud storage.

Each step is a simulated decision; no real network/cloud. Dummy data only.

See ../../Mobile-to-API-to-Cloud-Chains.md.  Run:  python3 vulnerable_chain.py
"""

# --- (2) API data store: objects keyed by id, each owned by a user ---
OBJECTS = {
    "1001": {"owner": "attacker", "note": "my own note"},
    "1002": {"owner": "victim",   "note": "victim private note", "cloud_token": "CANARY-7F3A-cloud"},
}

# --- (3) cloud storage reachable with a token (no scoping in the vulnerable design) ---
CLOUD_BUCKET = {"CANARY-7F3A-cloud": ["victim/photo1.jpg", "victim/backup.zip"]}


def pinning_enforced(device_rooted):
    # (1) client pinning is stripped on a rooted device -> API is observable/replayable
    return not device_rooted


def api_get_object(obj_id, caller):
    # BUG: no object-level authorization — returns any object by id
    return OBJECTS.get(obj_id)


def cloud_list(token):
    # BUG: token is unscoped — whoever holds it lists the whole bucket
    return CLOUD_BUCKET.get(token, [])


if __name__ == "__main__":
    print(f"[1] pinning enforced on attacker device? {pinning_enforced(device_rooted=True)}  -> API replayable")
    obj = api_get_object("1002", caller="attacker")        # attacker requests victim's object id
    print(f"[2] BOLA: attacker fetches obj 1002 owned by '{obj['owner']}' -> leaked note: {obj['note']!r}")
    token = obj.get("cloud_token")
    print(f"[3] object held an unscoped cloud token: {token}")
    print(f"    cloud objects now listable: {cloud_list(token)}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — pinning-strip + BOLA + unscoped token chain from the phone to")
    print("    another user's cloud data (CANARY-7F3A). Three 'mediums' compose into a High. Grade the CHAIN.")
