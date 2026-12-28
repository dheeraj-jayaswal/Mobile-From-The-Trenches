#!/usr/bin/env python3
"""
❌ VULNERABLE backup posture — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

BACKUP & CLOUD-SYNC EXPOSURE. A deterministic backup-manifest evaluator: the app stores secrets inside
the sandbox but the OS backup machinery sweeps them OUT of it, because allowBackup is on with no
exclusion rules (Android) and a Keychain item uses a broad accessibility class that rides into backups
and migrates to a new device (iOS).

See ../../Backup-and-Cloud-Sync-Exposure.md.  Run:  python3 vulnerable_app.py
"""

SECRET = "CANARY-7F3A-refresh-token"

# Android config
ANDROID = {
    "allowBackup": True,                 # BUG: data dir included in backups
    "backup_excludes": [],               # BUG: no exclusion rules
    "data_dir": {
        "shared_prefs/auth.xml": SECRET,  # durable secret written to prefs
        "databases/app.db": "profile rows",
    },
}

# iOS config: (file/keychain item, backed_up?, migrates_to_new_device?)
IOS = {
    "container_files": {"Documents/token.dat": {"secret": SECRET, "excluded_from_backup": False}},  # BUG
    "keychain": {"refresh_token": {"value": SECRET, "accessible": "AfterFirstUnlock"}},  # BUG: not ThisDeviceOnly
}

THIS_DEVICE_ONLY = ("WhenUnlockedThisDeviceOnly", "AfterFirstUnlockThisDeviceOnly",
                    "WhenPasscodeSetThisDeviceOnly")


def android_backed_up_secrets():
    if not ANDROID["allowBackup"]:
        return []
    return [(p, v) for p, v in ANDROID["data_dir"].items()
            if v == SECRET and p not in ANDROID["backup_excludes"]]


def ios_leaving_secrets():
    out = []
    for f, meta in IOS["container_files"].items():
        if meta["secret"] == SECRET and not meta["excluded_from_backup"]:
            out.append(("file", f))
    for k, meta in IOS["keychain"].items():
        if meta["value"] == SECRET and meta["accessible"] not in THIS_DEVICE_ONLY:
            out.append(("keychain", f"{k} ({meta['accessible']})"))
    return out


if __name__ == "__main__":
    print(f"[Android] secrets swept into backup: {android_backed_up_secrets()}")
    print(f"[iOS] secrets that leave via backup/migration: {ios_leaving_secrets()}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — CANARY-7F3A is stored in the sandbox but leaves it via backup:")
    print("    allowBackup + no excludes (Android) and a non-ThisDeviceOnly Keychain class (iOS).")
