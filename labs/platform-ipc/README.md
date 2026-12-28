# Lab: Exported Component → Sandbox Read → Fix

Backs **[Platform-Interaction-and-IPC.md](../../Platform-Interaction-and-IPC.md)**.
An offline stand-in for an Android IPC surface: an `exported` component with no permission guard and
no input validation lets any installed app invoke it and coerce it into reading a private sandbox file.
The fix un-exports it (or gates it with a signature permission) and replaces caller-controlled paths
with a resource allow-list.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy token `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ `exported=true`, no permission, caller-controlled path → sandbox read |
| `fixed_app.py` | ✅ not exported / signature permission + resource-key allow-list |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # another app invokes it, recovers CANARY-7F3A
python3 fixed_app.py        # unreachable from other apps; path traversal rejected
```

## Prove it for real (your own app + your own test device)

```bash
# Enumerate exported components of your throwaway app
adb shell dumpsys package com.example.lab | grep -A2 -i exported
# Invoke an exported activity/provider from the shell (acts as an unprivileged caller)
adb shell am start -n com.example.lab/.ExportResolverActivity --es path /data/data/com.example.lab/files/token.txt
# ContentProvider variant:
adb shell content query --uri content://com.example.lab.provider/secrets
# => if the component returns sandbox data to an arbitrary caller: EVIDENCE: VERIFIED (lab).
```

Then set `android:exported="false"` (or add a `signature`-level `android:permission`), validate inputs
against an allow-list, and confirm the same `am start`/`content query` now fails.

## Grades

- **EVIDENCE:** VERIFIED in the lab (reachable → sandbox read → blocked after fix).
- **FACT:** the exact default-export behavior differs by `targetSdk` (components with intent-filters,
  `android:exported` now mandatory on API 31+). Treat the specific API-level rule as **Unverified** until
  confirmed against the current Android docs for the `targetSdk` you test. No ATT&CK ID is asserted here.
