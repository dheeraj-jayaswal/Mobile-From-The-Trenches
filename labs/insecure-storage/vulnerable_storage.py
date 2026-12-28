#!/usr/bin/env python3
"""
❌ VULNERABLE at-rest storage — OFFLINE STAND-IN, LAB ONLY. Pure Python 3 stdlib, no device, no deps.

INSECURE DATA STORAGE. A deterministic stand-in for the Kotlin/Swift samples in this folder, so the
mechanic runs in the offline harness too. The app writes a session token to a world-of-the-sandbox
store (SharedPreferences / NSUserDefaults plist) in CLEARTEXT — anyone with the device/backup/sandbox
reads it at rest.

See ../../Insecure-Data-Storage.md and the Kotlin/Swift files here for the real on-device version.
Run:  python3 vulnerable_storage.py
"""

SESSION_TOKEN = "CANARY-7F3A-session"


def save_to_prefs(token):
    # BUG: cleartext write to an app-sandbox store (shared_prefs/auth.xml or defaults plist)
    return {"store": "shared_prefs/auth.xml", "at_rest_value": token, "encrypted": False}


def attacker_reads_at_rest(store):
    # device-holder / run-as / backup extraction reads the file as-is
    return store["at_rest_value"] if not store["encrypted"] else "<ciphertext>"


if __name__ == "__main__":
    store = save_to_prefs(SESSION_TOKEN)
    print(f"[*] wrote to {store['store']} (encrypted={store['encrypted']})")
    print(f"[*] attacker reads at rest: {attacker_reads_at_rest(store)}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — token CANARY-7F3A sits in cleartext in the sandbox store and")
    print("    is recoverable at rest. See the Kotlin/Swift samples + adb/Keychain proof in README.")
