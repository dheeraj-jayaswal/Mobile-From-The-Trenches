# Lab: Insecure Communication → MITM → Pinning Fix

Backs **[Insecure-Communication-and-Pinning-Bypass.md](../../Insecure-Communication-and-Pinning-Bypass.md)**.
A deterministic, offline stand-in for a mobile app's TLS trust decision: the vulnerable client trusts
any cert (no CA validation, no pinning) and leaks a session token to an intercepting proxy; the fixed
client validates the chain **and** pins the server SPKI, so the MITM cert is rejected.

> ⚠️ Lab only. Pure Python 3 stdlib — no network, no device, no deps. Dummy token `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_client.py` | ❌ trust-all TrustManager — accepts the proxy cert, token leaks |
| `fixed_client.py` | ✅ CA validation + SPKI pin set (primary + backup) — proxy cert rejected |

## Run it (offline stand-in)

```bash
python3 vulnerable_client.py   # proxy cert accepted → CANARY-7F3A readable by the MITM
python3 fixed_client.py        # proxy cert fails the pin → rejected, no leak
```

## Prove it for real (your own app + your own test device)

1. Build a throwaway app that trusts all certs (or ships a user-added-CA `network_security_config`).
2. Route the device through an intercepting proxy (Burp/mitmproxy) with its CA installed.
3. Observe the app's requests + session token in cleartext in the proxy. **EVIDENCE: VERIFIED (lab).**
4. Add SPKI pinning (OkHttp `CertificatePinner` / iOS `URLSession` delegate or TrustKit) and confirm the
   proxied connection now fails the handshake.

```kotlin
// ✅ OkHttp pinning (Android) — illustrative
val pinner = CertificatePinner.Builder()
    .add("api.example.com", "sha256/AAAA…", "sha256/BBBB…") // primary + backup
    .build()
```

## Why both grades matter

- **EVIDENCE:** VERIFIED in the lab (you planted the canary and saw it on the wire / blocked after the fix).
- **FACT:** that *a specific device/OS enforces a user-added CA a particular way* is **Unverified** here —
  confirm against current Android `network_security_config` behavior and the iOS ATS docs for the OS you test.

## Reality check

Pinning is **defense-in-depth**, not a root-of-trust: on a rooted/jailbroken device an attacker can hook
out the pin check (see [`../runtime-root-jailbreak-bypass/`](../runtime-root-jailbreak-bypass/)). Keep
server-side authorization strong and tokens short-lived regardless of pinning.
