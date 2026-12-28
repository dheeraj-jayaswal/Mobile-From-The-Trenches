#!/usr/bin/env python3
"""
❌ VULNERABLE "binary" + a recovery scanner — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

REVERSE ENGINEERING / BINARY PROTECTIONS. A deterministic stand-in for strings/resources recoverable
from a decompiled APK/IPA. The app embeds a signing/API secret as a client-side constant and relies on
"nobody will decompile it". The scanner models `apktool`/`strings`/Jadx recovering it in seconds.

See ../../Reverse-Engineering-and-Binary-Protections.md.  Run:  python3 vulnerable_app.py
"""
import re

# Stand-in for the app's DEX/strings/resources after unpacking. The secret is a client-side constant.
APP_ARTIFACTS = {
    "smali/com/example/lab/Keys.smali": 'const-string v0, "CANARY-7F3A-api-signing-key"',
    "res/values/strings.xml": '<string name="greeting">Welcome</string>',
    "assets/config.json": '{"base_url":"https://api.example.com","hmac":"CANARY-7F3A-api-signing-key"}',
    "lib/arm64-v8a/libnative.so": "....ELF....CANARY-7F3A-api-signing-key....",
}

SECRET_RE = re.compile(r"CANARY-[0-9A-Fa-f]{4}-[\w-]+")


def recover_secrets(artifacts):
    hits = {}
    for path, blob in artifacts.items():
        found = SECRET_RE.findall(blob)
        if found:
            hits[path] = sorted(set(found))
    return hits


if __name__ == "__main__":
    print("[*] Attacker unpacks the app and greps the recovered strings:")
    hits = recover_secrets(APP_ARTIFACTS)
    for path, secrets in hits.items():
        print(f"    {path}: {secrets}")
    print(f"\n[=] EVIDENCE: VERIFIED (lab) — the signing key CANARY-7F3A is recoverable from {len(hits)} client")
    print("    artifacts. A client-side secret in a shipped app is public. Obfuscation only slows this down.")
