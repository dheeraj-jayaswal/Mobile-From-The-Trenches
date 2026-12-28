#!/usr/bin/env python3
"""
✅ FIXED — LAB ONLY. The client check stays (as telemetry/defense-in-depth) but the SECURITY DECISION
moves server-side: the sensitive action requires a signed attestation (Play Integrity / App Attest)
that the SERVER verifies. Hooking the client's local boolean no longer matters — the server refuses to
authorize the action without a valid, server-verified attestation token, which a hooked client cannot mint.

We model attestation as a token the server validates; a compromised/hooked client cannot produce a token
the server accepts, so the server denies the action regardless of what the client claims locally.

Run:  python3 fixed_app.py
See ../../Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md.
"""

PROTECTED_ACTION = "CANARY-7F3A-high-value-transfer"


def client_claims_clean(hooked=False):
    # The client can lie (hook flips this). The server does NOT trust it.
    return True if hooked else False


def obtain_attestation(real_integrity):
    # Play Integrity / App Attest: a genuine, unmodified app+device yields a verifiable token.
    # A rooted/hooked environment cannot produce a token the server will accept.
    return "VALID-ATTESTATION" if real_integrity else "UNVERIFIABLE"


def server_authorizes(attestation_token):
    # Server-side verification is the actual gate.
    return attestation_token == "VALID-ATTESTATION"


def do_sensitive_action(real_integrity, hooked=False):
    _ = client_claims_clean(hooked)                 # logged as telemetry, not trusted
    token = obtain_attestation(real_integrity)
    if server_authorizes(token):
        return {"allowed": True, "result": PROTECTED_ACTION}
    return {"allowed": False, "result": None}


if __name__ == "__main__":
    print(f"[*] rooted device, client lies 'clean' (hooked): {do_sensitive_action(real_integrity=False, hooked=True)}")
    print(f"[*] genuine device + valid attestation:          {do_sensitive_action(real_integrity=True)}")
    print("\n[=] The decision is server-side: without a server-verified attestation token the action is")
    print("    denied, no matter what the hooked client claims. Client check is telemetry only. Closed.")
