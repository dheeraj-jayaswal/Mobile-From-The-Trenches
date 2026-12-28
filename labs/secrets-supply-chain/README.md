# Lab: Hardcoded Cloud Key + Vulnerable SDK → Token Broker + SBOM Fix

Backs **[Secrets-and-Mobile-Supply-Chain.md](../../Secrets-and-Mobile-Supply-Chain.md)**.
Two findings in one scan: a **live cloud credential** hardcoded in the app (direct cloud access once
recovered) and a **bundled third-party SDK** pinned to a flagged version. The fix moves credentials to a
runtime token broker (short-lived, scoped) and patches + SBOM-tracks dependencies.

> ⚠️ Lab only. Pure Python 3 stdlib — no deps, no network. The advisory feed is a **LAB FIXTURE** with
> placeholder IDs (`LAB-ADV-xxxx`), **not real CVEs** — confirm any real finding against NVD/vendor
> advisories this session. Dummy key `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_app.py` | ❌ cloud key in `config.json` + SDK versions matching the advisory fixture |
| `fixed_app.py` | ✅ runtime token broker (no client key) + patched deps + SBOM note |

## Run it (offline stand-in)

```bash
python3 vulnerable_app.py   # recovers CANARY-7F3A cloud key + flags 2 vulnerable SDKs (lab fixture)
python3 fixed_app.py        # no client secret; no flagged deps
```

## Prove it for real (your own app)

```bash
# Secrets in the app
apktool d app-release.apk -o out/ && grep -rniE 'AKIA|api[_-]?key|secret|CANARY-' out/
# Dependency inventory → confirm against REAL advisories (not the lab fixture)
./gradlew :app:dependencies      # Android
pod outdated                     # iOS/CocoaPods
# Then check each dependency+version against NVD / the vendor advisory. FACT: Verified only after that.
```

Then: remove client credentials (fetch scoped short-lived tokens from your backend), bump flagged deps
to patched versions, and generate an SBOM (e.g. CycloneDX) in CI so drift is caught.

## Grades

- **EVIDENCE:** VERIFIED in the lab that a hardcoded key is recoverable and a pinned version is
  detectable. The dependency *being vulnerable* is **STRONG SIGNAL at most** until the real advisory is
  confirmed — never present a version-match as a confirmed CVE.
- **FACT:** the advisory IDs here are **Unverified (lab fixture)**. Any CVE/advisory in a real report
  must be **Verified** against NVD/vendor this session. AWS key-format specifics: confirm current docs.
