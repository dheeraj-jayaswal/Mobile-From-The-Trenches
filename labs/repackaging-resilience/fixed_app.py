#!/usr/bin/env python3
"""
✅ FIXED resilience — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

Fixes (layered, defense-in-depth — the REAL gate is server-side):
  - the SERVER verifies a platform-integrity attestation (Play Integrity / App Attest) that a
    repackaged/hooked build cannot produce, and verifies the app's signing cert / build hash, and
  - the client's integrity + signature checks remain as layers, but they are NOT the decision.
A re-signed, hooked clone fails server attestation, so the protected path is refused.

Obfuscation/anti-static-analysis is explicitly graded as defense-in-depth (THEORETICAL as a standalone
control) — it is not what protects the feature; the server does.

Run:  python3 fixed_app.py
See ../../Repackaging-Anti-Tamper-and-Resilience.md.
"""

ORIGINAL_SIGNER = "sha256:OFFICIAL-dev-cert"
PROTECTED_FEATURE = "CANARY-7F3A-premium-path"


def obtain_attestation(genuine_build_and_device):
    # Only a genuine, unmodified app on a genuine device yields a verifiable token.
    return "VALID-ATTESTATION" if genuine_build_and_device else "UNVERIFIABLE"


def server_grants(attestation_token, running_signer):
    return attestation_token == "VALID-ATTESTATION" and running_signer == ORIGINAL_SIGNER


def run_protected(running_signer, genuine_build_and_device):
    token = obtain_attestation(genuine_build_and_device)        # server-verified
    if server_grants(token, running_signer):
        return {"ran": True, "feature": PROTECTED_FEATURE}
    return {"ran": False, "feature": None}


if __name__ == "__main__":
    clone = run_protected(running_signer="sha256:ATTACKER-cert", genuine_build_and_device=False)
    genuine = run_protected(running_signer=ORIGINAL_SIGNER, genuine_build_and_device=True)
    print(f"[*] repacked + re-signed + hooked clone: {clone}")
    print(f"[*] genuine build on genuine device:     {genuine}")
    print("\n[=] Server-verified attestation + signing/build-hash check is the gate — the repacked clone")
    print("    can't produce a valid token, so CANARY-7F3A-premium-path is refused. Obfuscation is")
    print("    defense-in-depth only (THEORETICAL as a standalone control). Resilience scoped per threat model. Closed.")
