#!/usr/bin/env python3
"""
❌ VULNERABLE exported-component evaluator — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

PLATFORM INTERACTION / IPC. A deterministic stand-in for an Android manifest + component that another
app (the "caller") can reach. This component is exported with no permission and trusts caller-supplied
input, so any installed app can invoke it and reach a sensitive sink (reading a private file).

See ../../Platform-Interaction-and-IPC.md.  Run:  python3 vulnerable_app.py
"""

# --- the victim app's private data (what the exported component can be coerced into returning) ---
PRIVATE_FILE = {"/data/data/com.example.lab/files/token.txt": "CANARY-7F3A-session"}

# --- manifest stand-in for the exported component ---
COMPONENT = {
    "name": "com.example.lab/.ExportResolverActivity",
    "exported": True,          # BUG: reachable by any app
    "permission": None,        # BUG: no signature/custom permission guard
}


def is_callable_by(caller_uid_is_same_app):
    # exported + no permission => any caller can invoke, regardless of UID
    if COMPONENT["permission"] is None:
        return COMPONENT["exported"] or caller_uid_is_same_app
    return caller_uid_is_same_app  # (not reached in the vulnerable config)


def handle_intent(extra_path):
    # BUG: no path validation — caller controls which file is read (path traversal into the sandbox)
    return PRIVATE_FILE.get(extra_path, f"<no file at {extra_path}>")


if __name__ == "__main__":
    print("[*] A malicious 3rd-party app invokes the exported component:")
    reachable = is_callable_by(caller_uid_is_same_app=False)
    print(f"    component reachable by another app? {reachable}")
    leaked = handle_intent("/data/data/com.example.lab/files/token.txt")
    print(f"    attacker-supplied path returned: {leaked}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — exported=true + no permission + unvalidated path lets any")
    print("    installed app read the sandbox file and recover CANARY-7F3A via `am start`/Intent.")
