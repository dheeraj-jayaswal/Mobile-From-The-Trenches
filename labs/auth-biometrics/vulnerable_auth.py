#!/usr/bin/env python3
"""
❌ VULNERABLE biometric gate — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

AUTH / BIOMETRICS done as a DECISION. The app asks the OS "did biometric succeed?" and, on a boolean
true, hands back the secret. Because the gate is just a branch on a client-side boolean, an instrumentation
hook (Frida) that forces the callback to "success" unlocks the secret without any real biometric.

See ../../Authentication-Authorization-and-Biometrics.md.  Run:  python3 vulnerable_auth.py
"""

SECRET = "CANARY-7F3A-unlocked"


def biometric_prompt(hooked=False):
    # real device: returns true only on a genuine match.
    # hooked=True models Frida overriding the callback to always report success.
    return True if hooked else False  # (no real finger/face in the lab)


def reveal_secret(hooked=False):
    if biometric_prompt(hooked):      # BUG: trust a boolean, not a crypto operation
        return SECRET
    return None


if __name__ == "__main__":
    print(f"[*] no biometric, no hook:     {reveal_secret(hooked=False)}")
    print(f"[*] attacker hooks the result: {reveal_secret(hooked=True)}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — the gate is a branch on a client boolean. Forcing the callback")
    print("    to 'success' returns CANARY-7F3A with no real biometric. Decisional biometrics are bypassable.")
