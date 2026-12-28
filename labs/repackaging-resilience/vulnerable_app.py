#!/usr/bin/env python3
"""
❌ VULNERABLE resilience — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

REPACKAGING / ANTI-TAMPER / MASVS-RESILIENCE. A deterministic integrity stand-in. The app:
  - verifies integrity with a CLIENT-ONLY boolean (hookable/removable),
  - does NOT verify its own signing certificate (a re-signed clone runs), and
  - has no server-verified attestation.
So a repackaged, re-signed build passes the check and runs the protected path.

See ../../Repackaging-Anti-Tamper-and-Resilience.md.  Run:  python3 vulnerable_app.py
"""

ORIGINAL_SIGNER = "sha256:OFFICIAL-dev-cert"
PROTECTED_FEATURE = "CANARY-7F3A-premium-path"


def client_integrity_ok(hooked=False):
    # BUG: client-only check; a hook forces "ok"
    tampered = True   # pretend the running build was modified
    return True if hooked else (not tampered)


def signature_verified(running_signer):
    # BUG: the app never actually checks its signing cert
    return True   # accepts any signer


def run_protected(running_signer, hooked=False):
    # no server attestation; decision is entirely client-side
    if signature_verified(running_signer) and client_integrity_ok(hooked):
        return {"ran": True, "feature": PROTECTED_FEATURE}
    return {"ran": False, "feature": None}


if __name__ == "__main__":
    # attacker repackaged + re-signed with their own key, and hooked the integrity boolean
    r = run_protected(running_signer="sha256:ATTACKER-cert", hooked=True)
    print(f"[*] repacked + re-signed clone runs protected path: {r}")
    print(f"[*] signature actually verified against {ORIGINAL_SIGNER}? no (accepts any signer)")
    print("\n[=] EVIDENCE: VERIFIED (lab) — a re-signed, hooked build runs CANARY-7F3A-premium-path.")
    print("    Client-only integrity + no signature check + no attestation = no real resilience.")
