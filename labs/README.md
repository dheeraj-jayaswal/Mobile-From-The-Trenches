# 🧪 Labs — Mobile-From-The-Trenches

Deliberately-vulnerable, **self-contained dummy samples** to go with the field notes. Each lab is a
*vulnerable* version, the *steps to prove it* in your own environment, and the *fixed* version — so
the theory on each page has something you can actually run, break, and repair.

> ⚠️ **Authorized / lab use only.** These samples are intentionally insecure. Build and run them only
> in apps and on devices **you own** (a throwaway project, an emulator, or a test device you control).
> Never drop vulnerable code into a production app, and never run the "attack" steps against software
> you are not authorized to test. Every sample uses **dummy data and canaries** — no real secrets.

## How these are meant to be used

These are **snippet-level samples**, not full app projects — drop the vulnerable file into a throwaway
Android (Kotlin) or iOS (Swift) project, run it, follow the *Prove it* steps, then swap in the fixed
version and confirm the finding is gone. Keeping them snippet-sized means they stay readable and
focused on the one issue, instead of burying it in a 50-file Gradle/Xcode project.

Each sample is **non-weaponized**: vulnerable-by-design code + how you'd demonstrate the flaw safely in
your own lab + the remediation. There are no working exploits against third-party software here.

## Index

| Lab | Page it backs | What you'll do |
|---|---|---|
| [`insecure-storage/`](insecure-storage/) | [Insecure-Data-Storage.md](../Insecure-Data-Storage.md) | Store a token in cleartext, recover it from the sandbox, then fix with Keystore/Keychain |
| [`pinning-bypass/`](pinning-bypass/) | [Insecure-Communication-and-Pinning-Bypass.md](../Insecure-Communication-and-Pinning-Bypass.md) | Trust-all client leaks a token to a MITM proxy → CA-validate + SPKI pin |
| [`platform-ipc/`](platform-ipc/) | [Platform-Interaction-and-IPC.md](../Platform-Interaction-and-IPC.md) | Exported component coerced into a sandbox read → un-export + resource allow-list |
| [`auth-biometrics/`](auth-biometrics/) | [Authentication-Authorization-and-Biometrics.md](../Authentication-Authorization-and-Biometrics.md) | Decisional biometric gate forced open → bind the secret to a biometric-released key |
| [`reversing-binary-protections/`](reversing-binary-protections/) | [Reverse-Engineering-and-Binary-Protections.md](../Reverse-Engineering-and-Binary-Protections.md) | Recover a client-side signing key from the decompiled app → server-side minting |
| [`root-jailbreak-bypass/`](root-jailbreak-bypass/) | [Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md](../Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md) | Hook a client-only root check → move the decision to server-verified attestation |
| [`crypto-misuse/`](crypto-misuse/) | [Cryptography-Misuse.md](../Cryptography-Misuse.md) | Hardcoded key + ECB pattern leakage → hardware-bound key + random-nonce AEAD |
| [`webviews-hybrid/`](webviews-hybrid/) | [WebViews-and-Hybrid-Apps.md](../WebViews-and-Hybrid-Apps.md) | JS bridge + no allow-list reads the sandbox → drop file bridge + first-party allow-list |
| [`secrets-supply-chain/`](secrets-supply-chain/) | [Secrets-and-Mobile-Supply-Chain.md](../Secrets-and-Mobile-Supply-Chain.md) | Hardcoded cloud key + flagged SDK → runtime token broker + patched, SBOM-tracked deps |
| [`privacy-permissions/`](privacy-permissions/) | [Privacy-Permissions-and-Data-Collection.md](../Privacy-Permissions-and-Data-Collection.md) | Over-permission + undisclosed PII egress before consent → minimize + consent-gate |
| [`mobile-api-cloud-chains/`](mobile-api-cloud-chains/) | [Mobile-to-API-to-Cloud-Chains.md](../Mobile-to-API-to-Cloud-Chains.md) | Pinning-strip + BOLA + unscoped token chain to another user's cloud → break it server-side |

**✅ Every core attack-surface page has a runnable lab (11/11).** The offline labs are deterministic
pure-Python stand-ins (no device/emulator/deps) that model each vuln→fix mechanic; every README also
gives the real on-device proof steps (`adb`, Burp/mitmproxy, Frida, `apktool`/`jadx`, `aapt`).

### Beyond the Core (depth topics)

| Lab | Page it backs | What you'll do |
|---|---|---|
| [`deep-link-hijacking/`](deep-link-hijacking/) | [Deep-Links-and-URL-Scheme-Hijacking.md](../Deep-Links-and-URL-Scheme-Hijacking.md) | Unverified scheme steals an OAuth code + `url=` → WebView redirect → verified App/Universal Links + allow-list |
| [`ui-data-leakage/`](ui-data-leakage/) | [UI-and-Local-Data-Leakage.md](../UI-and-Local-Data-Leakage.md) | Clipboard/snapshot/screenshot/keyboard leaks → `FLAG_SECURE`, snapshot blanking, secure entry |
| [`overlay-tapjacking/`](overlay-tapjacking/) | [Overlay-Tapjacking-and-Accessibility-Abuse.md](../Overlay-Tapjacking-and-Accessibility-Abuse.md) | Obscured tap + a11y automation approve an action → obscured-touch filtering + hardware-bound confirm |
| [`backup-cloud-sync/`](backup-cloud-sync/) | [Backup-and-Cloud-Sync-Exposure.md](../Backup-and-Cloud-Sync-Exposure.md) | Secret swept out of the sandbox by backup → `allowBackup=false`/excludes + `...ThisDeviceOnly` |
| [`push-fcm-abuse/`](push-fcm-abuse/) | [Push-Notifications-and-FCM-APNs-Abuse.md](../Push-Notifications-and-FCM-APNs-Abuse.md) | Lock-screen secret + payload-driven action + token/key leak → minimal payload + server authz |
| [`repackaging-resilience/`](repackaging-resilience/) | [Repackaging-Anti-Tamper-and-Resilience.md](../Repackaging-Anti-Tamper-and-Resilience.md) | Re-signed clone + hooked integrity runs protected path → server-verified attestation (defense-in-depth) |

**✅ All 6 Beyond-the-Core depth topics have pages + labs (17/17 pages, 17 labs total).**

> The `pinning-bypass`, `platform-ipc`, `auth-biometrics` and `reversing-binary-protections` labs are
> **offline pure-Python stand-ins** (deterministic evaluators/simulators, no device/emulator/deps) that
> model the vuln→fix mechanic so the theory runs anywhere; each README also gives the real on-device
> proof steps (`adb`, Burp/mitmproxy, Frida, `apktool`/`jadx`).

## Run every lab at once

```bash
bash labs/run_all.sh      # runs all offline vulnerable_* + fixed_* (34 scripts), PASS/FAIL, non-zero exit on any error
```

A GitHub Actions workflow ([`.github/workflows/labs.yml`](../.github/workflows/labs.yml)) runs the same
harness on every push/PR touching `labs/`, so the samples never bit-rot. Pure Python 3 stdlib — no deps,
no device, no network. A lab dir with a `.skip_run_all` marker is skipped. `insecure-storage/` ships both
an offline Python stand-in (run here) **and** native Kotlin/Swift samples (run on-device per its README).

## Optional: real-tool tier

Two flagship labs include an optional `*_optional.py` that runs the step against a **real tool** instead
of the offline stand-in. Both **skip cleanly (exit 0)** when the tool/device/credentials are absent, and
are **excluded from `run_all.sh`/CI** (their filename isn't `vulnerable_*`/`fixed_*`):

- [`reversing-binary-protections/mobsf_optional.py`](reversing-binary-protections/mobsf_optional.py) —
  upload an APK **you own** to **your own** OWASP MobSF server and pull its secret scan.
  ```bash
  pip install requests
  export MOBSF_URL=http://localhost:8000 MOBSF_API_KEY=... LAB_APK=/path/to/your.apk
  python3 labs/reversing-binary-protections/mobsf_optional.py
  ```
- [`root-jailbreak-bypass/frida_optional.py`](root-jailbreak-bypass/frida_optional.py) — attach Frida to
  **your own** throwaway app and force the client root check to "clean" (the server-attested build still refuses).
  ```bash
  pip install frida-tools
  export LAB_PACKAGE=com.example.lab   # your throwaway app
  python3 labs/root-jailbreak-bypass/frida_optional.py
  ```

These touch only apps/servers you own, ship no exploit for third-party software, and never run in CI.

## Conventions

- `Vulnerable*` = the bad version (what you're testing for). `Secure*` = the fixed version.
- Canary values look like `CANARY-XXXX` so you can grep for your own planted marker, never real data.
- Commands assume a **rooted Android test device/emulator** or a **jailbroken iOS test device** where
  filesystem/keychain access is needed — your own devices only.
