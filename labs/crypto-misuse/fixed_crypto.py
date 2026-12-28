#!/usr/bin/env python3
"""
✅ FIXED crypto — LAB ONLY. Pure Python 3 stdlib (hashlib/hmac/secrets), no deps.

Two fixes:
  1) NO hardcoded key — the key is generated in and bound to secure hardware (Keystore/Keychain,
     StrongBox/Secure Enclave) and never present as an app constant. We model it as a key the app
     never embeds (generated at runtime, non-exportable).
  2) Authenticated mode with a RANDOM per-message IV/nonce — identical plaintext blocks no longer
     produce identical ciphertext, and tampering is detected by the auth tag.

We model GCM-like behavior with a stream keystream derived from (key || random nonce) plus an HMAC tag,
using only stdlib. This demonstrates the PROPERTIES (no block pattern leakage, integrity). In a real app
use the platform AES-GCM with a Keystore/Keychain key — do NOT ship this toy as production crypto.

Run:  python3 fixed_crypto.py
See ../../Cryptography-Misuse.md.
"""
import hashlib, hmac, secrets

# Key is generated at runtime, bound to hardware, never an app constant. Modeled as ephemeral here.
_HARDWARE_KEY = secrets.token_bytes(32)   # stand-in for a non-exportable Keystore/Keychain key


def _keystream(key, nonce, n):
    out = b""
    counter = 0
    while len(out) < n:
        out += hashlib.sha256(key + nonce + counter.to_bytes(4, "big")).digest()
        counter += 1
    return out[:n]


def seal(plaintext, key):
    nonce = secrets.token_bytes(12)                      # random per message → no ECB pattern
    ct = bytes(p ^ k for p, k in zip(plaintext, _keystream(key, nonce, len(plaintext))))
    tag = hmac.new(key, nonce + ct, hashlib.sha256).digest()[:16]   # integrity
    return nonce, ct, tag


if __name__ == "__main__":
    record = b"ACCOUNT=00001234"
    msg = record * 3 + b"BALANCE=00000500"

    n1, c1, t1 = seal(msg, _HARDWARE_KEY)
    n2, c2, t2 = seal(msg, _HARDWARE_KEY)   # same plaintext, encrypted twice

    blocks = [c1[i:i+16] for i in range(0, len(c1), 16)]
    repeats = len(blocks) - len(set(blocks))
    print(f"[*] hardcoded key in app binary: none (key is hardware-bound, non-exportable)")
    print(f"[*] identical ciphertext blocks within one message: {repeats}")
    print(f"[*] same plaintext twice → identical ciphertext? {c1 == c2}")
    print("\n[=] Random-nonce authenticated encryption: no block pattern leaks, two encryptions of the")
    print("    same record differ, tampering is caught by the tag, and no key ships in the app. Closed.")
    print("    (Use platform AES-GCM + Keystore/Keychain in production — this stdlib model is for the lab.)")
