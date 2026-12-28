# Lab: Insecure Data Storage → Recovery → Fix

Backs **[Insecure-Data-Storage.md](../../Insecure-Data-Storage.md)**. You'll store a session token the
wrong way, recover it from the app sandbox as an attacker with the device, then store it the right way
and confirm it's no longer readable at rest.

> ⚠️ Your own throwaway app + your own test device/emulator only. Dummy token (`CANARY-7F3A`), no real data.

---

## Files

| File | Role |
|---|---|
| `VulnerableStorage.kt` | ❌ Android — writes the token to `SharedPreferences` in cleartext |
| `SecureStorage.kt` | ✅ Android — key in Android Keystore, ciphertext only at rest |
| `VulnerableStorage.swift` | ❌ iOS — writes the token to `NSUserDefaults` (plist) in cleartext |
| `SecureStorage.swift` | ✅ iOS — Keychain item with a strict accessibility class |
| `vulnerable_storage.py` | ❌ offline Python stand-in — cleartext at-rest write, read back at rest |
| `fixed_storage.py` | ✅ offline Python stand-in — hardware-bound key, only ciphertext at rest |

> The two `*_storage.py` files are an **offline stand-in** (pure Python 3 stdlib) so this flagship lab
> also runs in `labs/run_all.sh` / CI alongside the real Kotlin/Swift samples above. Run the native
> samples on a device/emulator for the real at-rest proof (`adb run-as` / Keychain inspection below).

---

## Run it (your lab)

1. Create a throwaway Android (Kotlin) and/or iOS (Swift) project.
2. Call the vulnerable `save()` with the canary token, e.g. `VulnerableStore(context).save("CANARY-7F3A")`.
3. Exercise the app so the value is actually written to disk.

## Prove it (attacker with the device)

**Android** (rooted device / emulator, or a debuggable build via `run-as`):

```bash
# Pull the app's private prefs and grep for the planted canary
adb shell "run-as com.example.lab cat /data/data/com.example.lab/shared_prefs/auth.xml"
adb shell "run-as com.example.lab grep -r CANARY /data/data/com.example.lab/"
# => the token is sitting there in cleartext. EVIDENCE: VERIFIED (you planted it, you recovered it at rest).
```

**iOS** (jailbroken test device — inspect the app container):

```bash
# NSUserDefaults is a plist in the app container's Library/Preferences
plutil -p "<AppContainer>/Library/Preferences/com.example.lab.plist" | grep -i canary
# => cleartext token in the plist.
```

## Fix it

Swap `VulnerableStorage` for `SecureStorage`, re-run step 2, then repeat the *Prove it* commands:

- **Android** — the prefs/file now contain only ciphertext; the AES key lives in the Android Keystore
  (hardware-backed where available) and never leaves it. (Note: `androidx.security:security-crypto`
  /`EncryptedSharedPreferences` was **deprecated Apr 2025, v1.1.0-alpha07** — this sample uses the
  Keystore directly, which is the current guidance.)
- **iOS** — the value is a Keychain item with `kSecAttrAccessibleWhenUnlockedThisDeviceOnly`; it's no
  longer in the plist and is excluded from backups.

The grep/plutil checks should now return **nothing** — the finding is closed.

> Takeaway: "it's in the app's private sandbox" is not encryption-at-rest. The device holder, a backup,
> or a forensic image reads cleartext. Secrets belong in the OS keystore, not in prefs/plist.
