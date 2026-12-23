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

*(More labs land as the hands-on rollout continues — one flagship lab per attack surface.)*

## Conventions

- `Vulnerable*` = the bad version (what you're testing for). `Secure*` = the fixed version.
- Canary values look like `CANARY-XXXX` so you can grep for your own planted marker, never real data.
- Commands assume a **rooted Android test device/emulator** or a **jailbroken iOS test device** where
  filesystem/keychain access is needed — your own devices only.
