#!/usr/bin/env python3
"""
✅ FIXED — LAB ONLY. The secret is removed from the client entirely: signing/token minting happens
server-side, the app holds only a short-lived token it fetched at runtime, and binary hardening
(R8/ProGuard, native stripping, anti-tamper) is applied as DEFENSE-IN-DEPTH — not as the control that
keeps the secret safe. The same scanner now finds no durable secret.

Run:  python3 fixed_app.py
See ../../Reverse-Engineering-and-Binary-Protections.md.
"""
import re

# After the fix: no signing key anywhere on the client. Config points at the server that mints tokens.
APP_ARTIFACTS = {
    "smali/com/example/lab/a.smali": "const-string v0, \"a\"   # names stripped by R8",
    "res/values/strings.xml": '<string name="greeting">Welcome</string>',
    "assets/config.json": '{"base_url":"https://api.example.com","token_endpoint":"/v1/token"}',
    "lib/arm64-v8a/libnative.so": "....ELF.... (symbols stripped) ....",
}

SECRET_RE = re.compile(r"CANARY-[0-9A-Fa-f]{4}-[\w-]+")


def recover_secrets(artifacts):
    hits = {p: sorted(set(SECRET_RE.findall(b))) for p, b in artifacts.items() if SECRET_RE.search(b)}
    return hits


if __name__ == "__main__":
    hits = recover_secrets(APP_ARTIFACTS)
    print(f"[*] secrets recoverable from the shipped app: {hits if hits else 'none'}")
    print("\n[=] No client-side signing key to steal — minting is server-side, the app carries only a")
    print("    short-lived runtime token. Obfuscation/anti-tamper raise the cost but are NOT the control.")
    print("    EVIDENCE on 'obfuscation alone': THEORETICAL as a defense — it delays, it does not prevent. Closed.")
