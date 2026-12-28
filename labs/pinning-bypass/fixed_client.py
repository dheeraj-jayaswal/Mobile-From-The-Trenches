#!/usr/bin/env python3
"""
✅ FIXED TLS client — LAB ONLY. The client validates the chain to a trusted CA AND pins the server's
public key (SPKI), with a backup pin for rotation. The intercepting-proxy cert fails the pin, so the
MITM is rejected and no token leaks.

(Note: on a rooted/jailbroken device an attacker can still strip pinning — so pinning is defense-in-
depth; keep server-side authz strong and tokens short-lived. See the runtime-root-jailbreak lab.)

Run:  python3 fixed_client.py
See ../../Insecure-Communication-and-Pinning-Bypass.md.
"""

SESSION_TOKEN = "CANARY-7F3A-session"

PINSET = {"AAAA-real-server-key", "BBBB-backup-rotation-key"}   # SPKI pins (primary + backup)

REAL_CERT = {"spki_sha256": "AAAA-real-server-key", "trusted_ca": True}
PROXY_CERT = {"spki_sha256": "EVIL-burp-proxy-key", "trusted_ca": False}


def tls_accepts(cert):
    # validate CA + hostname (modeled as trusted_ca) AND require the pin
    return cert["trusted_ca"] and cert["spki_sha256"] in PINSET


def send_request(cert):
    if tls_accepts(cert):
        return {"delivered_to": cert["spki_sha256"], "leaked_token": SESSION_TOKEN}
    return {"delivered_to": "connection refused", "leaked_token": None}


if __name__ == "__main__":
    print(f"[*] proxy MITM cert accepted? {tls_accepts(PROXY_CERT)}  -> {send_request(PROXY_CERT)['leaked_token']}")
    print(f"[*] real server cert accepted? {tls_accepts(REAL_CERT)}  -> token flows only to the real server")
    print("\n[=] The MITM cert fails the pin (and CA check) → rejected, no token leak. Pinning is")
    print("    defense-in-depth (a rooted device can strip it) — keep server-side authz + short tokens. Closed.")
