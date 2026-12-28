#!/usr/bin/env python3
"""
✅ FIXED biometric gate — LAB ONLY. The secret is wrapped by a hardware-backed key that is released by
the Keystore/Keychain ONLY on a successful biometric (CryptoObject / SecAccessControl). The app never
sees a "success boolean" it can be tricked by — it gets usable key material or nothing. Forcing the
callback yields no key, so the ciphertext stays undecryptable.

We model the key release as "the OS returns the unwrap key only on a real biometric". A forced callback
does NOT produce the key, so decrypt fails.

Run:  python3 fixed_auth.py
See ../../Authentication-Authorization-and-Biometrics.md.
"""
import hashlib

# SECRET stored only as ciphertext; the unwrap key lives behind the biometric in secure hardware.
_UNWRAP_KEY = b"hardware-bound-key-never-in-app-memory"
_PLAINTEXT = b"CANARY-7F3A-unlocked"


def _xor(data, key):
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


CIPHERTEXT = _xor(_PLAINTEXT, hashlib.sha256(_UNWRAP_KEY).digest())


def os_release_key(real_biometric):
    # The OS releases the biometric-bound key ONLY on a genuine match. A forced/hooked callback
    # does not satisfy the hardware, so no key is returned.
    return hashlib.sha256(_UNWRAP_KEY).digest() if real_biometric else None


def reveal_secret(real_biometric):
    key = os_release_key(real_biometric)
    if key is None:
        return None
    return _xor(CIPHERTEXT, key).decode(errors="replace")


if __name__ == "__main__":
    print(f"[*] forced/hooked callback (no real biometric): {reveal_secret(real_biometric=False)}")
    print(f"[*] genuine biometric match:                    {reveal_secret(real_biometric=True)}")
    print("\n[=] The secret is bound to a hardware key released only by a real biometric (CryptoObject /")
    print("    SecAccessControl). No success-boolean to spoof → forcing the callback yields nothing. Closed.")
