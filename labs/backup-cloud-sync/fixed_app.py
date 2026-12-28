#!/usr/bin/env python3
"""
✅ FIXED backup posture — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

Fixes:
  - Android: allowBackup=false (or dataExtractionRules that EXCLUDE the credential store) — the secret
    is not in the backup set,
  - iOS: sensitive container files marked NSURLIsExcludedFromBackupKey, and the Keychain item uses a
    ...ThisDeviceOnly accessibility class so it neither backs up nor migrates, and
  - secrets are short-lived + server-revocable so any older copy ages out.

The same evaluator now finds nothing leaving the sandbox.

Run:  python3 fixed_app.py
See ../../Backup-and-Cloud-Sync-Exposure.md.
"""

SECRET = "CANARY-7F3A-refresh-token"

ANDROID = {
    "allowBackup": False,                         # fixed
    "backup_excludes": ["shared_prefs/auth.xml"], # also excluded even if backup re-enabled
    "data_dir": {"shared_prefs/auth.xml": SECRET, "databases/app.db": "profile rows"},
}

IOS = {
    "container_files": {"Documents/token.dat": {"secret": SECRET, "excluded_from_backup": True}},
    "keychain": {"refresh_token": {"value": SECRET, "accessible": "AfterFirstUnlockThisDeviceOnly"}},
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
            out.append(("keychain", k))
    return out


if __name__ == "__main__":
    print(f"[Android] secrets swept into backup: {android_backed_up_secrets() or 'none'}")
    print(f"[iOS] secrets that leave via backup/migration: {ios_leaving_secrets() or 'none'}")
    print("\n[=] allowBackup off + excludes (Android) and ThisDeviceOnly + excluded-from-backup (iOS) →")
    print("    CANARY-7F3A stays on the device and never enters a backup set. Closed.")
