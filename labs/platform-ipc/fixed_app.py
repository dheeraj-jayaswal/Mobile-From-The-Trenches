#!/usr/bin/env python3
"""
✅ FIXED component — LAB ONLY. The component is NOT exported (or is guarded by a signature-level custom
permission), and it validates/allow-lists the requested resource instead of trusting caller input.
A third-party caller can no longer reach it, and even an authorized caller can't traverse the sandbox.

Run:  python3 fixed_app.py
See ../../Platform-Interaction-and-IPC.md.
"""

PRIVATE_FILE = {"/data/data/com.example.lab/files/token.txt": "CANARY-7F3A-session"}

COMPONENT = {
    "name": "com.example.lab/.ExportResolverActivity",
    "exported": False,                       # not reachable by other apps
    "permission": "com.example.lab.SIGNATURE",  # if exported, only same-signing-key apps
}

# server/app decides the mapping; callers pass a key, never a path
ALLOWED = {"profile_card": "/data/data/com.example.lab/files/public_card.txt"}


def is_callable_by(caller_uid_is_same_app, caller_holds_signature_perm=False):
    if not COMPONENT["exported"]:
        return caller_uid_is_same_app
    return caller_uid_is_same_app or caller_holds_signature_perm


def handle_intent(resource_key):
    # allow-list: caller picks a key, not a filesystem path; unknown key => rejected
    path = ALLOWED.get(resource_key)
    if path is None:
        return "<rejected: unknown resource key>"
    return "<returns only the explicitly-allow-listed resource>"


if __name__ == "__main__":
    print(f"[*] reachable by another app? {is_callable_by(caller_uid_is_same_app=False)}")
    print(f"[*] attacker tries a raw path:      {handle_intent('/data/data/com.example.lab/files/token.txt')}")
    print(f"[*] authorized caller, valid key:   {handle_intent('profile_card')}")
    print("\n[=] Not exported + signature permission + key allow-list → the sandbox file is unreachable")
    print("    from other apps and path traversal is impossible. CANARY-7F3A stays private. Closed.")
