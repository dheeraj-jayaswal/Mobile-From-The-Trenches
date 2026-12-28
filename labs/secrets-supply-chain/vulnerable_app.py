#!/usr/bin/env python3
"""
❌ VULNERABLE secrets + supply chain — LAB ONLY. Pure Python 3 stdlib, no deps, no network.

SECRETS & MOBILE SUPPLY CHAIN. Two issues modeled deterministically:
  1) a live cloud credential hardcoded in the app (recoverable → direct cloud access), and
  2) a bundled third-party SDK pinned to a version flagged as vulnerable in a local advisory feed
     (stand-in — NOT a real CVE lookup).

The advisory data below is a LAB FIXTURE, not a live feed. Any real finding must be confirmed against
the vendor advisory / NVD this session before use.

See ../../Secrets-and-Mobile-Supply-Chain.md.  Run:  python3 vulnerable_app.py
"""
import re

# --- app strings/resources (stand-in for the unpacked app) ---
APP_STRINGS = {
    "assets/config.json": '{"aws_key":"CANARY-7F3A-AKIA-demo","region":"eu-west-1"}',
    "res/raw/firebase.json": '{"api_key":"CANARY-7F3A-fb-demo"}',
}

# --- declared dependencies (stand-in for a Gradle/Pods lockfile) ---
DEPENDENCIES = [
    ("com.example.analytics", "1.2.0"),
    ("com.example.imageloader", "3.0.1"),
    ("com.example.netclient", "0.9.4"),
]

# --- LAB FIXTURE advisory feed (placeholder IDs, NOT real CVEs) ---
ADVISORIES = {
    ("com.example.imageloader", "3.0.1"): "LAB-ADV-0001 (fixed in 3.0.2) — [Unverified placeholder]",
    ("com.example.netclient", "0.9.4"): "LAB-ADV-0002 (fixed in 1.0.0) — [Unverified placeholder]",
}

SECRET_RE = re.compile(r"CANARY-[0-9A-Fa-f]{4}-[\w-]+")


def scan_secrets(strings):
    return {p: sorted(set(SECRET_RE.findall(b))) for p, b in strings.items() if SECRET_RE.search(b)}


def scan_deps(deps):
    return [(name, ver, ADVISORIES[(name, ver)]) for name, ver in deps if (name, ver) in ADVISORIES]


if __name__ == "__main__":
    print("[*] Hardcoded cloud credentials recovered from the app:")
    for p, s in scan_secrets(APP_STRINGS).items():
        print(f"    {p}: {s}")
    print("\n[*] Bundled dependencies matching the LAB advisory fixture:")
    for name, ver, adv in scan_deps(DEPENDENCIES):
        print(f"    {name}@{ver} -> {adv}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — live cloud key CANARY-7F3A ships in the app (direct cloud")
    print("    access) AND vulnerable SDK versions are bundled. FACT on the advisory IDs: Unverified (lab fixture).")
