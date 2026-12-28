#!/usr/bin/env python3
"""
❌ VULNERABLE TLS client — LAB ONLY. Pure Python 3, no network, no device, no deps.

INSECURE COMMUNICATION / NO PINNING. A deterministic TLS-trust evaluator standing in for a mobile
app's cert validation. This client uses a trust-all TrustManager (accepts ANY certificate) and no
pinning, so an intercepting-proxy cert is accepted and the session token is readable by a MITM.

See ../../Insecure-Communication-and-Pinning-Bypass.md.  Run:  python3 vulnerable_client.py
"""

# the app sends this over the connection
SESSION_TOKEN = "CANARY-7F3A-session"

# a cert the client is presented with (server's real cert vs an intercepting-proxy cert)
REAL_CERT = {"spki_sha256": "AAAA-real-server-key", "trusted_ca": True}
PROXY_CERT = {"spki_sha256": "EVIL-burp-proxy-key", "trusted_ca": False}  # attacker MITM cert


def tls_accepts(cert):
    # BUG: trust-all — no CA validation, no hostname check, no pinning
    return True


def send_request(cert):
    if tls_accepts(cert):
        # the MITM who presented `cert` now sees the plaintext inside TLS
        return {"delivered_to": cert["spki_sha256"], "leaked_token": SESSION_TOKEN}
    return {"delivered_to": "server", "leaked_token": None}


if __name__ == "__main__":
    print("[*] App connects through an intercepting proxy (attacker MITM cert):")
    r = send_request(PROXY_CERT)
    print(f"    TLS accepted the proxy cert? {tls_accepts(PROXY_CERT)}")
    print(f"    token visible to {r['delivered_to']}: {r['leaked_token']}")
    print(f"\n[=] EVIDENCE: VERIFIED (lab) — trust-all client accepts the MITM cert; the session token")
    print("    CANARY-7F3A is readable on the wire. No pinning, no validation = full MITM.")
