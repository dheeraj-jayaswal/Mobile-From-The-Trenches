# Insecure Communication & Certificate-Pinning Bypass — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Data in transit between app and backend · **MASVS:** MASVS-NETWORK (+ MASVS-CRYPTO) · **Mobile Top 10 (2024):** M5 Insecure Communication *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Adversary-in-the-Middle / Network traffic capture *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Medium → Critical — weak transport means every request/response is readable/forgeable on a hostile network. The twist on mobile: **you (the tester) often need to break pinning just to see the traffic**, so this page is both a *finding* class and a *prerequisite skill* for assessing the API behind the app.
>
> **Real-world impact:** Mobile apps live on untrusted networks (café Wi-Fi, hostile carriers, rogue APs). If TLS is weak, misvalidated, or carrying secrets in the wrong place, an adversary-in-the-middle reads tokens and PII and tampers with responses. And because many apps pin, the tester must defeat pinning on a test device to inspect the API at all — which is itself a finding when it's the *only* control standing between the app and a MITM.

---

## 🧭 How To Read This Page

**Fundamentals → The Catalogue → Phase 1 (observe) → Phase 2 (bypass pinning safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** TLS protects data in transit *only if the client validates the server correctly and refuses to downgrade*. On mobile, two things go wrong: (1) the app accepts bad TLS (plaintext fallback, trust-all, no hostname check, user-CA trust), or (2) the app pins correctly, which is good — but pinning is the *only* thing standing between it and a MITM, and if it's bypassable the rest of the transport story collapses.

**Why pinning matters to the tester:** to assess the API that the app talks to, you must see the traffic. If the app pins, your intercepting proxy's CA is rejected and you see nothing. So "bypass pinning on a test device" is a routine, legitimate step — and how *hard* it is tells you how well-defended the app is.

**Glossary:**

```
TLS validation     Client checks the server cert chains to a trusted CA + hostname matches.
Certificate pinning Client additionally requires a SPECIFIC cert/public key (not just any trusted CA).
  - Cert pinning       pins the leaf/intermediate certificate (breaks on rotation).
  - Public-key pinning pins the SPKI (survives cert reissue with same key) — usually preferred.
Trust-all / NSAllowsArbitraryLoads   App disables validation or allows cleartext — a flaw.
User CA vs system CA  Android (API 24+) ignores user-added CAs by default unless the app opts in.
MITM / AitM        Adversary positioned to read/modify traffic (rogue AP, ARP, malicious proxy).
```

**The two-part question:**

```
1. Is transport SOUND?  HTTPS everywhere, modern TLS, hostname+chain validated, no cleartext
   fallback, no trust-all, secrets not in URL/query, no sensitive data over non-TLS channels.
2. Is pinning PRESENT and ROBUST?  If present, how is it done (SPKI vs cert, native vs JS,
   OS network-security-config vs library), and how easily does it fall to Frida/objection?
```

---

## 📖 The Catalogue (what goes wrong)

```
TRANSPORT FLAWS
  • Cleartext/HTTP endpoints or http→https redirects that leak the first request.
  • Trust-all TrustManager (Android) / disabled validation; no hostname verification.
  • iOS ATS weakened: NSAllowsArbitraryLoads=true / per-domain exceptions.
  • Accepts user-added CAs (Android networkSecurityConfig trusting "user") → trivial MITM.
  • Weak TLS versions/ciphers; mixed content; secrets in URL/query string.
  • Sensitive data over non-HTTPS channels (analytics, images, websockets ws://).

PINNING WEAKNESSES
  • No pinning at all (relies on OS trust store → any trusted/forced CA MITMs it).
  • Pinning present but bypassable with stock Frida/objection scripts (no anti-instrumentation).
  • Pinning only in native/JS layer while another path (WebView, SDK) is unpinned.
  • Cert pinning (not SPKI) with no backup pin → fragile + encourages "turn it off" hotfixes.
```

---

## 🔍 Phase 1 — Observe The Traffic

```
PROXY SETUP (test device you own)
  1. Burp/mitmproxy/Caido; install the proxy CA as a SYSTEM CA on the test device
     (Android: system store on rooted device/emulator; user CA won't be trusted by API-24+ apps).
  2. Route device through the proxy; exercise the app.

WHAT TO LOOK FOR BEFORE touching pinning
  • Any cleartext/HTTP? Secrets in URL/query? Tokens in headers over non-TLS? → findings already.
  • Does traffic flow (no pinning) or does TLS fail (pinning present)?

STATIC CHECKS
  • Android: res/xml network_security_config (cleartextTrafficPermitted, trust-anchors "user",
    pin-set), manifest usesCleartextTraffic, custom TrustManager/HostnameVerifier in code.
  • iOS: Info.plist ATS keys (NSAllowsArbitraryLoads, exception domains), pinning libs.
```

---

## 🧪 Phase 2 — Bypassing Pinning Safely (to assess the API)

```
LEGITIMATE, SCOPED, TEST-DEVICE ONLY:
  • objection — `android sslpinning disable` / `ios sslpinning disable` (quick, covers common libs).
  • Frida scripts — universal-unpinning style hooks for OkHttp/TrustKit/NSURLSession/Flutter/
    React Native, etc.
  • Repackage — patch the network_security_config / smali to trust user CAs, re-sign the TEST build.
  • Flutter — pins via BoringSSL; needs a targeted hook (objection alone often won't catch it).

WHAT THE RESULT TELLS YOU (grade it):
  • Pinning falls to a stock objection one-liner → EVIDENCE: pinning present but WEAK (STRONG
    SIGNAL that an attacker with a rooted device / repackaged app defeats it).
  • No pinning, and a forced/trusted CA MITMs it → VERIFIED insecure transport (you read the
    plaintext traffic end-to-end).
  • Pinning resists stock bypass + has anti-Frida/root detection → note it as a genuine control.
```

> Breaking pinning on **your test device** to see the API is normal and in-scope. The *finding* is not "I bypassed pinning" by itself — it's either (a) there was no pinning and a MITM reads everything, or (b) pinning was the sole transport defense and it falls trivially. Always say which, and never MITM real users' traffic.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — MITM → token theft → ATO
  Weak/absent pinning on a hostile network → AitM reads the session/refresh token → replay
  against the API (→ API/AppSec repos) → account takeover.

Chain B — Response tampering → client logic bypass
  App trusts server responses implicitly; AitM rewrites a response (price, entitlement, "isPremium",
  feature flag, balance) → client-side trust bug with business impact.

Chain C — Gateway to the whole API assessment
  Bypassing pinning unlocks the entire backend API for testing (BOLA/BFLA/mass-assignment) — the
  transport finding is also the key that opens the larger API findings.

Chain D — Downgrade / cleartext first request
  http→https redirect or a cleartext analytics/image call leaks a token/identifier before TLS.

Chain E — Mobile → cloud
  Intercepted backend calls reveal cloud endpoints/keys (→ Cloud repo) usable directly.
```

---

## 🌍 Real-World Incidents

```
Absent/weak pinning + MITM token theft
  A recurring finding in public mobile audits: no pinning (or trust-all) lets a network attacker
  read tokens/PII. FACT: Likely as a class — cite the specific report/CVE you use.

ATS / cleartext regressions
  Apps shipping NSAllowsArbitraryLoads or usesCleartextTraffic to "make it work" are repeatedly
  flagged. FACT: Likely as a class — cite the specific case.
```

> Transport issues are a config/validation class. Cite the specific public audit or CVE you reference and confirm it; don't invent a CVE.

---

## 🧰 Tooling & Automation

```
• Intercept — Burp Suite / mitmproxy / Caido (+ system-CA install on the test device).
• Bypass — objection (sslpinning disable), Frida (universal unpinning scripts), apktool + uber-
  apk-signer (repackage/re-sign a TEST build), Flutter-specific hooks.
• Static — MobSF, jadx/apktool (read network_security_config, TrustManager), plist/ATS review.
• Network — tcpdump/Wireshark to confirm cleartext, mapping of all hosts the app talks to.
```

> Version-aware: OkHttp/TrustKit/Flutter versions change what bypass works; record them. Universal scripts drift — expect to adapt the hook per app.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain A** (no effective pinning; AitM on a hostile network reads token → ATO):

```
Vector: CVSS:4.0/AV:A/AC:L/AT:P/PR:N/UI:N/VC:H/VI:H/VA:N/SC:H/SI:H/SA:N

Reasoning:
  AV:A        adjacent — attacker must be on the network path (rogue AP / same LAN / carrier).
  AC:L / AT:P low complexity; Present precondition = the victim is on an attacker-controlled path.
  PR:N / UI:N no app privileges; no victim action beyond using the app on that network.
  VC:H / VI:H read + tamper of the session → full account read/write via the API.
  SC:H / SI:H subsequent = the backend account/data the stolen token unlocks.
```

> EVIDENCE: reasoned, not official. **Attack Vector = Adjacent** is the honest default for classic MITM (not Network) — don't inflate to AV:N unless a remote path (e.g. a malicious proxy the app auto-trusts) applies. If pinning is present but trivially bypassed, score the realistic attacker (rooted device / repackaged app) and say so.

---

## 🛡️ Remediation

```
1. HTTPS everywhere, modern TLS. No cleartext; no http→https redirect carrying secrets;
   disable NSAllowsArbitraryLoads; usesCleartextTraffic=false; TLS 1.2+.
2. Validate correctly. Never trust-all; enforce hostname + chain validation; don't trust
   user-added CAs (Android networkSecurityConfig: system anchors only in production).
3. Pin — properly. Prefer SPKI (public-key) pinning with a BACKUP pin and a rotation plan;
   pin on EVERY network path (native + WebView + SDKs); consider OS network-security-config pins.
4. Defense in depth. Pinning is not a silver bullet (a rooted device can strip it) — keep
   server-side authz strong; short-lived tokens; re-auth on sensitive actions; bind tokens
   to device where feasible.
5. Don't put secrets in URLs/query. Headers/body over TLS only; keep tokens out of logs/analytics.
6. Detect tampering server-side. Don't trust client-sent "isPremium"/price/entitlement — the
   server is the authority.
```

---

## 📡 Detection & Logging (defender's view)

```
• Catch config regressions in CI: scan for trust-all TrustManager, NSAllowsArbitraryLoads,
  usesCleartextTraffic, user-CA trust, missing pin-set (MASVS-NETWORK gate).
• On-device MITM is hard to detect client-side; focus backend: anomaly on token use from new
  device/IP, impossible travel, short token TTL so a captured token expires fast.
• App-level: optional pinning-failure telemetry (a spike may indicate MITM or a broken pin
  rollout — distinguish the two before alerting).
```

---

## 🧩 Platform Notes

```
• Android — API 24+ ignores user CAs unless the app opts in via networkSecurityConfig; that's a
  defense, but a rooted device/system-CA install defeats it for testing; check the XML carefully.
• iOS — ATS defaults to requiring TLS; look for NSAllowsArbitraryLoads / exception domains that
  re-open cleartext; NSURLSession/TrustKit pinning patterns.
• Flutter / React Native / hybrid — the network stack differs (BoringSSL for Flutter); pinning
  and bypass are framework-specific; a "pinned" native layer with an unpinned WebView is common.
```

---

## 🧪 Build-a-Lab

```
• Point a test app at an HTTPS backend; intercept with Burp (system CA); then add OkHttp SPKI
  pinning and watch interception break; then defeat it with objection and see it return.
• Build a trust-all variant and show full MITM to understand the worst case.
• OWASP MASTG network test cases + community vulnerable apps for pinning labs. FACT: confirm
  current recommended targets on mas.owasp.org.
```

Your own test devices/apps; never intercept real users' traffic.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/pinning-bypass/`](labs/pinning-bypass/)** — trust-all client leaks a session token to a MITM proxy → CA-validate + SPKI pin. Dummy `CANARY-7F3A`, non-weaponized.

> **Your own throwaway app + test device only.** Two things to feel here: a transport flaw (trust-all), and the routine tester step of bypassing pinning to see the API.

**❌ Vulnerable (Android)** — a trust-all `TrustManager` disabling validation (classic "make it work" bug):

```kotlin
val trustAll = arrayOf<TrustManager>(object : X509TrustManager {
    override fun checkClientTrusted(c: Array<X509Certificate>, a: String) {}
    override fun checkServerTrusted(c: Array<X509Certificate>, a: String) {}   // BUG: accepts ANY cert
    override fun getAcceptedIssuers() = arrayOf<X509Certificate>()
})
val ctx = SSLContext.getInstance("TLS").apply { init(null, trustAll, SecureRandom()) }
// any proxy CA is now accepted → full MITM, no pinning needed
```

**🎯 Prove it** — route the device through Burp/mitmproxy (system CA on your test device) and read the plaintext API traffic; look for tokens, secrets-in-URL, cleartext endpoints. If the app *pins* instead, bypass it on your test device to proceed:

```bash
objection -g com.example.lab explore
# then: android sslpinning disable      (iOS: ios sslpinning disable)
# traffic now flows through the proxy → assess the API (BOLA/BFLA, see the API repo)
```

**✅ Fixed** — real validation + SPKI (public-key) pinning with a backup pin (OkHttp):

```kotlin
val pinner = CertificatePinner.Builder()
    .add("api.example.com", "sha256/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=")  // primary pin
    .add("api.example.com", "sha256/BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB=")  // backup pin (rotation)
    .build()
val client = OkHttpClient.Builder().certificatePinner(pinner).build()
// default TrustManager (no trust-all) + pinning. Note: a rooted device can still strip pinning —
// so keep server-side authz strong; pinning is defense-in-depth, not the boundary.
```

> The *finding* is never "I bypassed pinning." It's either **no pinning → MITM reads everything** (VERIFIED), or **pinning was the sole defense and fell to a stock one-liner** (STRONG SIGNAL). State which.

---

## ✅ Tester's Checklist

```
[ ] Proxied the app; checked for cleartext/HTTP, secrets in URL/query, tokens over non-TLS
[ ] Read Android network_security_config (cleartext, user trust-anchors, pin-set) + manifest
[ ] Read iOS ATS keys (NSAllowsArbitraryLoads, exception domains)
[ ] Determined whether pinning is present and on which paths (native/WebView/SDK)
[ ] Bypassed pinning on a TEST device (objection/Frida/repackage); graded how easily it fell
[ ] Verified MITM impact with a canary/test token; proved read and (if applicable) tamper
[ ] Checked for trust-all TrustManager / disabled hostname verification in code
[ ] Graded EVIDENCE; scored CVSS v4.0 with an honest Attack Vector (Adjacent for classic MITM)
[ ] Mapped to MASVS-NETWORK / MASVS-CRYPTO and (verified) Mobile Top 10 M5
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — absent/weak pinning and ATS/cleartext regressions as common findings; cite the specific audit/CVE in a deliverable.
- **FACT: Verified (platform behavior)** — Android API 24+ ignores user-added CAs by default unless the app opts in (Android network security config docs; confirm live).
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted here; confirm per engagement.
- **EVIDENCE note** — "bypassed pinning" alone is not the finding; the finding is no-pinning-MITM (VERIFIED) or pinning-as-sole-defense-falls-trivially (STRONG SIGNAL). CVSS AV is usually Adjacent, not Network — justify it.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-NETWORK, MASVS-CRYPTO (mas.owasp.org).
- OWASP MASTG v2.0.0 — network communication test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M5 Insecure Communication.
- Android Developers — Network Security Configuration; user vs system CA behavior.
- Apple — App Transport Security (ATS) documentation.
- objection / Frida project docs (SSL pinning bypass).
- MITRE ATT&CK for Mobile — adversary-in-the-middle / network capture (map technique ID).
