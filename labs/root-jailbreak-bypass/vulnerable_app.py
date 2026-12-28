#!/usr/bin/env python3
"""
❌ VULNERABLE root/jailbreak gate — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

RUNTIME INSTRUMENTATION / ROOT-JAILBREAK BYPASS. The app makes a security decision purely on a
CLIENT-SIDE boolean: isCompromised() -> block. Because the whole check runs on the attacker's device,
an instrumentation hook (Frida) flips the result and the protected flow proceeds. The sensitive action
is granted locally, with no server re-check.

See ../../Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md.  Run:  python3 vulnerable_app.py
"""

PROTECTED_ACTION = "CANARY-7F3A-high-value-transfer"


def is_compromised_device(hooked=False):
    # Real device: inspects su/Magisk/jailbreak markers and returns True on a rooted/jailbroken phone.
    # hooked=True models Frida overriding this method to always return False.
    real_signal = True          # pretend this is a rooted/jailbroken test device
    return False if hooked else real_signal


def do_sensitive_action(hooked=False):
    if is_compromised_device(hooked):      # BUG: client-only decision, no server attestation
        return {"allowed": False, "result": None}
    return {"allowed": True, "result": PROTECTED_ACTION}


if __name__ == "__main__":
    print(f"[*] rooted device, no hook:   {do_sensitive_action(hooked=False)}")
    print(f"[*] attacker hooks the check: {do_sensitive_action(hooked=True)}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — the root check is a client boolean. Hooking it to False lets")
    print("    the protected action run on a compromised device. A client-only gate protects nothing.")
