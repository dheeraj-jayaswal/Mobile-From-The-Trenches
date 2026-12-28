# Lab: Backup/Cloud-Sync Exfil → Exclude + ThisDeviceOnly Fix

Backs **[Backup-and-Cloud-Sync-Exposure.md](../../Backup-and-Cloud-Sync-Exposure.md)**.
The secret is stored correctly *inside* the sandbox, then copied *out* of it by the OS backup machinery:
`allowBackup=true` with no exclusion rules (Android) and a non-`ThisDeviceOnly` Keychain class + an
un-excluded container file (iOS). The fix stops the secret from entering the backup set.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy token `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ allowBackup + no excludes; broad Keychain class + un-excluded file |
| `fixed_app.py` | ✅ allowBackup=false/excludes + `...ThisDeviceOnly` + excluded-from-backup |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # CANARY-7F3A appears in the Android + iOS backup sets
python3 fixed_app.py        # nothing leaves the sandbox
```

## Prove it for real (your own app + your own test device)

```bash
# Android (where adb backup is supported on the target OS)
adb backup -f lab.ab com.example.lab
# unpack lab.ab (abe/openssl + tar) then:
grep -r CANARY extracted/        # allowBackup=true + no excludes => secret is in the backup
# iOS: create a Finder/iCloud backup, restore to a SECOND test device, check whether the
#      Keychain item + container file came across (broad accessibility class migrates).
```

Then set `android:allowBackup="false"` / `dataExtractionRules` excludes, mark iOS files
`NSURLIsExcludedFromBackupKey`, use a `...ThisDeviceOnly` Keychain class, and confirm the secret no
longer leaves.

## Grades

- **EVIDENCE:** VERIFIED in the lab (secret in backup set pre-fix; absent post-fix).
- **FACT:** backup defaults, `adb backup` support, and Keychain-class behavior are version-gated —
  **Verify per target**. Honest **CVSS v4.0** vector is usually **AV:P/L** (needs the device or its
  backup), not AV:N. ATT&CK ID / Mobile Top 10 M-number **Unverified** as written. Pairs with the
  `insecure-storage` lab — the storage fix must also set the right backup/accessibility flags.
