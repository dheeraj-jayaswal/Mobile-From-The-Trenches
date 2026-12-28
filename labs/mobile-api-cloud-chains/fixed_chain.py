#!/usr/bin/env python3
"""
✅ FIXED mobile→API→cloud chain — LAB ONLY. Pure Python 3 stdlib, no device, no network.

The chain is broken at the server-side links that actually matter (the client pinning strip is assumed —
you cannot rely on the device):
  (2) the API enforces OBJECT-LEVEL authorization: a caller may only read objects they own, and
  (3) cloud access uses SHORT-LIVED, SCOPED tokens minted per request for exactly the caller's prefix,
      so even a leaked token can't list another user's data.

Even with pinning stripped and the API fully observable, the attacker gets nothing that isn't theirs.

Run:  python3 fixed_chain.py
See ../../Mobile-to-API-to-Cloud-Chains.md.
"""

OBJECTS = {
    "1001": {"owner": "attacker", "note": "my own note"},
    "1002": {"owner": "victim",   "note": "victim private note"},
}

# cloud access is brokered: a token is scoped to a single user's prefix and short-lived
CLOUD = {
    "attacker": ["attacker/photo.jpg"],
    "victim":   ["victim/photo1.jpg", "victim/backup.zip"],
}


def api_get_object(obj_id, caller):
    obj = OBJECTS.get(obj_id)
    if obj is None or obj["owner"] != caller:          # object-level authorization
        return {"error": "403 forbidden (not owner)"}
    return obj


def mint_scoped_token(caller):
    # server mints a token scoped to the caller's own prefix only (modeled as the caller id)
    return {"scope": caller, "ttl": "5m"}


def cloud_list(token):
    return CLOUD.get(token["scope"], [])


if __name__ == "__main__":
    print(f"[2] attacker fetches victim's object 1002 -> {api_get_object('1002', caller='attacker')}")
    print(f"[2] attacker fetches own object 1001       -> {api_get_object('1001', caller='attacker')}")
    tok = mint_scoped_token("attacker")
    print(f"[3] scoped token {tok} lists only: {cloud_list(tok)}")
    print("\n[=] Object-level authz blocks the BOLA read and the scoped, short-lived token limits cloud")
    print("    access to the caller's own prefix. Pinning-strip no longer matters — the chain is broken")
    print("    server-side, where it must be. Victim's CANARY data is unreachable. Closed.")
