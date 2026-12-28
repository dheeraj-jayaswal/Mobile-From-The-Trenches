#!/usr/bin/env python3
"""
✅ FIXED secrets + supply chain — LAB ONLY. Pure Python 3 stdlib, no deps, no network.

Fixes:
  1) no cloud credentials on the client — the app fetches short-lived, scoped tokens at runtime from a
     backend token broker (STS-style); config carries only endpoints, and
  2) dependencies are patched to non-flagged versions and tracked in an SBOM, so the same scanner finds
     no live secret and no flagged dependency.

Advisory data is the same LAB FIXTURE as the vulnerable file — confirm real findings against the vendor
advisory / NVD this session.

Run:  python3 fixed_app.py
See ../../Secrets-and-Mobile-Supply-Chain.md.
"""
import re

APP_STRINGS = {
    "assets/config.json": '{"token_broker":"https://api.example.com/v1/token","region":"eu-west-1"}',
    "res/raw/firebase.json": '{"app_id":"1:demo:android:public-non-secret"}',  # app id is not a secret
}

DEPENDENCIES = [
    ("com.example.analytics", "1.2.0"),
    ("com.example.imageloader", "3.0.2"),   # patched
    ("com.example.netclient", "1.0.0"),     # patched
]

ADVISORIES = {
    ("com.example.imageloader", "3.0.1"): "LAB-ADV-0001 (fixed in 3.0.2) — [Unverified placeholder]",
    ("com.example.netclient", "0.9.4"): "LAB-ADV-0002 (fixed in 1.0.0) — [Unverified placeholder]",
}

SECRET_RE = re.compile(r"CANARY-[0-9A-Fa-f]{4}-[\w-]+")


def scan_secrets(strings):
    return {p: sorted(set(SECRET_RE.findall(b))) for p, b in strings.items() if SECRET_RE.search(b)}


def scan_deps(deps):
    return [(n, v, ADVISORIES[(n, v)]) for n, v in deps if (n, v) in ADVISORIES]


if __name__ == "__main__":
    secrets_found = scan_secrets(APP_STRINGS)
    flagged = scan_deps(DEPENDENCIES)
    print(f"[*] cloud secrets in the shipped app: {secrets_found if secrets_found else 'none'}")
    print(f"[*] bundled deps matching advisories:  {flagged if flagged else 'none'}")
    print("\n[=] No client-side cloud key (runtime token broker, scoped + short-lived) and deps patched +")
    print("    tracked in an SBOM → scanner is clean. Confirm real advisories against NVD/vendor. Closed.")
