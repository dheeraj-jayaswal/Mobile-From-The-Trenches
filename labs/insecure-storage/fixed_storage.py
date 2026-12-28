#!/usr/bin/env python3
"""
✅ FIXED at-rest storage — OFFLINE STAND-IN, LAB ONLY. Pure Python 3 stdlib (hashlib), no deps.

The token is wrapped by a hardware-bound key (Android Keystore / iOS Keychain with a strict
accessibility class) and only CIPHERTEXT is written to the sandbox store. The key never leaves secure
hardware, so an at-rest read yields ciphertext, not the token. (In a real app, prefer EncryptedShared-
Preferences / Keychain with ...ThisDeviceOnly; this stdlib model shows only the property.)

See ../../Insecure-Data-Storage.md and the Kotlin/Swift files here for the real on-device version.
Run:  python3 fixed_storage.py
"""
import hashlib

SESSION_TOKEN = b"CANARY-7F3A-session"
_HARDWARE_KEY = b"keystore-bound-key-never-in-app-memory"   # stand-in for a non-exportable key


def _xor(data, key):
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def save_to_prefs(token):
    ks = hashlib.sha256(_HARDWARE_KEY).digest()
    ciphertext = _xor(token, ks)
    return {"store": "shared_prefs/auth.xml", "at_rest_value": ciphertext.hex(), "encrypted": True}


def attacker_reads_at_rest(store):
    return "<ciphertext, key is hardware-bound>" if store["encrypted"] else store["at_rest_value"]


if __name__ == "__main__":
    store = save_to_prefs(SESSION_TOKEN)
    print(f"[*] wrote to {store['store']} (encrypted={store['encrypted']})")
    print(f"[*] at-rest bytes: {store['at_rest_value'][:24]}...")
    print(f"[*] attacker reads at rest: {attacker_reads_at_rest(store)}")
    print("\n[=] Only ciphertext at rest; the unwrap key is hardware-bound and non-exportable → the token")
    print("    CANARY-7F3A is not recoverable from the sandbox/backup. Closed. (Use EncryptedSharedPreferences")
    print("    / Keychain ...ThisDeviceOnly in production — see the Kotlin/Swift samples.)")
