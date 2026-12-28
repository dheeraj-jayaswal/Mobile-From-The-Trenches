# Authentication, Authorization & Biometrics (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Who the app thinks you are, and what it lets you do · **MASVS:** MASVS-AUTH · **Mobile Top 10 (2024):** M3 Insecure Authentication/Authorization, M1 Improper Credential Usage *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Credential abuse / bypass of local authentication *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** High → Critical — auth is the gate. The defining mobile mistake is **enforcing auth/authorization on the client** (which the attacker controls) instead of the server. Biometrics add a seductive-but-weak local gate that is often the *only* thing protecting a stored session.
>
> **Real-world impact:** If the app decides "logged in / is premium / is admin" on the device, a rooted phone or a Frida hook flips it. If a local biometric prompt is the only barrier to a stored token, defeating the prompt (or just reading the token) is game over. This page covers both the *local* auth gate (biometrics, PIN, local-auth) and the *mobile-specific* server-auth issues (token handling, OAuth-on-mobile, session).

---

## 🧭 How To Read This Page

**Fundamentals → The Catalogue → Phase 1 (map) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** on mobile, **the client is hostile**. Any authentication or authorization decision made *on the device* can be observed and overridden by someone who controls the device (root/jailbreak + Frida). Real auth is a **server** decision validated on every request; the device's job is to collect credentials and present a token — not to be the arbiter of access.

**Where biometrics fit (and where they don't):** Face ID / fingerprint are a **local unlock gesture**, not server authentication. Done right, the biometric unlocks a **Keychain/Keystore-bound key** that is required to use a secret (cryptographic binding). Done wrong, the app just calls "did biometric succeed?" and, on `true`, proceeds — a boolean a Frida hook forces to `true`. The difference between those two designs is the whole finding.

**Glossary:**

```
Local authentication   On-device gate (biometric/PIN) to unlock the app or a stored secret.
Server authentication   The backend verifies identity and issues a token — the real gate.
Biometric-bound key     A Keystore/Keychain key whose use REQUIRES a biometric (crypto binding) —
                        the correct, hard-to-bypass design.
Decisional biometric     App checks "biometric OK?" then proceeds on a boolean — bypassable.
Token (session/refresh)  Credential presented to the API; lifetime/storage/binding matter.
OAuth on mobile          Authorization Code + PKCE is the correct public-client flow; implicit is dead.
Step-up / re-auth        Requiring auth again for sensitive actions.
```

**The two questions:**

```
1. LOCAL gate: is it decisional (a boolean the attacker flips) or cryptographic (biometric-bound
   Keystore/Keychain key that's actually needed to decrypt/sign)?
2. SERVER auth: are identity AND authorization enforced server-side on every request, with sane
   token lifetime/storage/binding and a correct OAuth (code+PKCE) flow?
```

---

## 📖 The Catalogue (what goes wrong)

```
LOCAL AUTH / BIOMETRICS
  • Decisional biometric: success → proceed on a boolean (Frida forces true).
  • Biometric result not tied to any key material; secret usable without the biometric.
  • PIN/pattern validated client-side; the "correct PIN" or a bypass lives in the app.
  • "Logged-in" / "isPremium" / "isAdmin" state decided and trusted client-side.
  • Root/jailbreak defeats the local gate entirely (assume it can).

SERVER AUTH / TOKENS (mobile-specific)
  • No/weak server-side authorization → BOLA/BFLA reachable through the app (→ API repo).
  • Long-lived / non-expiring tokens; no revocation; refresh tokens stored insecurely (→ storage page).
  • Token not bound to device/app; lifted token replays anywhere.
  • OAuth misuse: implicit flow, missing PKCE, redirect-URI/custom-scheme interception, auth code
    theft via a malicious app claiming the scheme.
  • Weak "remember me"/auto-login secrets; predictable device-trust tokens.
  • No step-up re-auth for sensitive actions.
```

---

## 🔍 Phase 1 — Map The Auth Model

```
1. Identify every gate: launch gate (biometric/PIN), login, and per-action checks.
2. Determine WHERE each decision is made — device or server. Intercept the API (see the comms/
   pinning page) and watch what actually gets verified server-side.
3. Biometrics: read the code — LocalAuthentication (iOS LAContext) / BiometricPrompt (Android).
   Is there a CryptoObject / Keystore key requiring the biometric, or just a success callback?
4. Tokens: capture them; check lifetime, storage, whether they're device-bound, revocation.
5. OAuth: trace the flow — code+PKCE? redirect via Universal/App Link or raw custom scheme?
6. Authorization: can one user's token reach another user's objects/functions (test server-side)?
```

---

## 🧪 Phase 2 — Proving It Safely

```
LOCAL GATE (test device you own):
  • Decisional biometric: hook the result (objection `ios ui biometrics_bypass`, or a Frida hook
    on BiometricPrompt/LAContext) and show the app proceeds WITHOUT a real biometric → EVIDENCE:
    VERIFIED the gate is decisional, not cryptographic.
  • If the secret is biometric-BOUND (CryptoObject/SecAccessControl), show that the hook does NOT
    yield the secret → that's a PASS; record it as a genuine control.

SERVER AUTH:
  • Use TWO test accounts you own. Take account A's token and request account B's object/function.
    If it works → VERIFIED BOLA/BFLA through the app (redact real data; use test accounts).
  • Token lifetime: replay an old token after "logout"/expiry; show it still works → VERIFIED.
  • OAuth: show implicit flow / missing PKCE / scheme-interception feasibility → grade STRONG
    SIGNAL unless you demonstrate code interception with a proof app.
```

> Prove local-gate weakness by **hooking your own test device** and showing the app proceeds without a real biometric. Prove server-auth weakness with **two accounts you own** — never another user's data. The strongest, cleanest proof of "client-side auth" is forcing the decision and watching the app obey.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — Stored token + weak local gate → full ATO on a lost/stolen/rooted device
  Session token in storage, "protected" only by a decisional biometric → read the token (storage
  page) or flip the biometric → replay against API → account takeover.

Chain B — Client-side authorization → privilege escalation
  App hides admin/premium behind a client flag; flip it with Frida → privileged features, and if
  the server trusts the client's claim, real escalation (→ API repo BFLA).

Chain C — BOLA through the app
  Server doesn't check object ownership; the app is just the client → A reads B's data via the API.

Chain D — OAuth code interception
  Malicious app claims the custom redirect scheme → steals the auth code → account access
  (mitigated by PKCE + Universal/App Links; its absence is the finding — ties to the IPC page).

Chain E — Non-expiring / unrevocable token
  A single leaked token (from storage/MITM/logs) grants indefinite access.
```

---

## 🌍 Real-World Incidents

```
Client-side auth / biometric bypass
  Decisional biometric checks and client-trusted "premium/admin" flags defeated by instrumentation
  are a recurring mobile finding. FACT: Likely as a class — cite the specific report/CVE you use.

OAuth-on-mobile code interception
  Custom-scheme redirect interception by a malicious app (pre-PKCE / without verified links) is a
  documented class; PKCE for public clients is the standardised fix. FACT: Likely as a class —
  confirm the specific advisory/RFC.
```

> Auth issues are a per-app class with public CVEs and well-known OAuth guidance (PKCE for public clients). Cite the specific source you reference; don't invent a CVE or RFC number from memory.

---

## 🧰 Tooling & Automation

```
• Local-gate bypass — objection (biometrics_bypass), Frida hooks on BiometricPrompt / LAContext /
  evaluatePolicy; jadx/Hopper to read the auth logic.
• API/authz — Burp/mitmproxy (after pinning bypass) for BOLA/BFLA with two test accounts; Autorize-
  style checks adapted to the mobile API.
• OAuth — trace the flow in the proxy; inspect redirect handling (scheme vs Universal/App Link).
• Token analysis — decode JWTs (check exp/alg/claims), test revocation and replay.
```

> Version-aware: record OS + tool versions; biometric APIs and bypass hooks shift per release. The decisive work (two-account authz testing) is manual.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain B** (client-side authorization: app trusts a device-side "isAdmin"/entitlement the server also honours → privilege escalation):

```
Vector: CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:H/VA:N/SC:H/SI:H/SA:N

Reasoning:
  AV:N        the escalated privilege acts over the network against the backend API.
  AC:L / AT:N straightforward once the client check is found and hooked.
  PR:L        attacker needs a valid low-priv account (their own).
  UI:N        no victim interaction.
  VC:H / VI:H admin/entitled access → read + write of privileged data/functions.
  SC:H / SI:H subsequent systems = the backend data the role unlocks.
```

> EVIDENCE: reasoned, not official. If the server actually re-checks and only the *UI* was gated client-side, the real impact collapses to "hidden-feature exposure" — score that honestly (much lower). The crux is **does the server trust the client's claim?** Verify server-side before scoring high.

---

## 🛡️ Remediation

```
1. Authenticate and authorize on the SERVER, every request. The device never decides access;
   the backend checks identity AND object/function ownership (kills BOLA/BFLA).
2. Make biometrics cryptographic, not decisional. Gate a Keystore/Keychain key behind the
   biometric (Android BiometricPrompt + CryptoObject; iOS SecAccessControl with biometryCurrentSet)
   so the secret is UNUSABLE without a real biometric — not a boolean the app trusts.
3. Tokens done right. Short-lived access tokens + revocable refresh tokens; store in Keystore/
   Keychain (→ storage page); bind to device/app where feasible; invalidate on logout server-side.
4. OAuth for public clients: Authorization Code + PKCE, redirect via Universal/App Links (verified),
   never implicit, never a raw custom scheme that another app can claim.
5. Step-up re-auth for sensitive actions (payments, changing email/2FA, admin).
6. Assume root/jailbreak. Local gates are UX + defense-in-depth, not the security boundary; the
   server is. (Resilience controls are a separate layer — see the reversing/RASP page.)
```

---

## 📡 Detection & Logging (defender's view)

```
• Server-side is where auth abuse is detectable: authorization failures, cross-object access
  attempts, token replay from new device/IP, impossible travel, use of revoked/expired tokens.
• Short token TTL + server-side revocation shrink the value of any lifted token.
• On-device biometric bypass is hard to see client-side; rely on the crypto binding so a bypass
  yields nothing, plus backend anomaly detection.
• Alert on sensitive actions that didn't follow a step-up re-auth.
```

---

## 🧩 Platform Notes

```
• Android — BiometricPrompt with a CryptoObject is the correct binding; a bare
  authenticate()+success callback is decisional; class-3 (strong) biometrics needed for crypto
  binding; root defeats decisional gates.
• iOS — LAContext.evaluatePolicy is decisional; the robust pattern is a Keychain item with
  SecAccessControl (.biometryCurrentSet / .userPresence) so the key use itself requires the
  biometric; jailbreak defeats decisional checks.
• Both — "logout" must invalidate server-side; clearing a local flag is not logout.
```

---

## 🧪 Build-a-Lab

```
• Build an app with (a) a decisional biometric (success → show secret) and (b) a biometric-bound
  Keystore/Keychain key; hook both with objection/Frida and show only (a) falls.
• Stand up two test accounts against a small API and practise BOLA/BFLA through the app.
• Trace an OAuth code+PKCE flow vs an implicit/custom-scheme flow and show interception risk.
• OWASP MASTG auth test cases + community vulnerable apps. FACT: confirm current targets on
  mas.owasp.org.
```

Your own test accounts/devices/apps; never touch another user's data; root/jailbreak test devices only.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/auth-biometrics/`](labs/auth-biometrics/)** — a decisional biometric gate is forced open → bind the secret to a biometric-released key. Dummy `CANARY-7F3A`, non-weaponized.

> **Your own app + test device.** The whole finding is *decisional vs cryptographically-bound* biometrics.

**❌ Vulnerable (Android)** — the app proceeds on a biometric *success boolean*:

```kotlin
prompt.authenticate(promptInfo)   // onAuthenticationSucceeded { showSecret(storedToken) }
// BUG: "did biometric pass?" is a boolean a hook can force to true; the token isn't bound to it
```

**🎯 Prove it** — force the callback / bypass the gate on a test device:

```bash
objection -g com.example.lab explore      # then:  android ... biometrics bypass
# or a Frida hook on onAuthenticationSucceeded → the protected screen opens with NO real biometric.
# EVIDENCE: VERIFIED the gate is decisional. (Server-trusted "isPremium"/"isAdmin" flags bypass the same way.)
```

**✅ Fixed** — bind a Keystore key to the biometric so the secret is unusable without it:

```kotlin
val spec = KeyGenParameterSpec.Builder(alias, ENCRYPT or DECRYPT)
    .setBlockModes(GCM).setEncryptionPaddings(NONE)
    .setUserAuthenticationRequired(true)                 // key use REQUIRES a fresh biometric
    .build()
prompt.authenticate(promptInfo, BiometricPrompt.CryptoObject(cipher))  // forcing a boolean yields nothing
// and: authorize every sensitive action SERVER-SIDE — the device never decides access.
```

> iOS equivalent: `LAContext.evaluatePolicy` (decisional, falls to a hook) vs a Keychain item with `SecAccessControl(.biometryCurrentSet)` (the key itself requires the biometric).

---

## ✅ Tester's Checklist

```
[ ] Mapped every gate (launch/login/per-action) and whether each decision is device- or server-side
[ ] Determined if biometrics are decisional or cryptographically bound (CryptoObject/SecAccessControl)
[ ] Hooked the biometric on a test device; showed whether the app proceeds without a real biometric
[ ] Tested authorization with TWO own accounts (BOLA/BFLA) server-side through the API
[ ] Checked token lifetime, storage, device-binding, logout/revocation, replay of old tokens
[ ] Traced the OAuth flow (code+PKCE? verified redirect? scheme-interception risk?)
[ ] Checked for step-up re-auth on sensitive actions
[ ] Verified whether the SERVER re-checks client claims before scoring any client-side-auth finding
[ ] Graded EVIDENCE; scored CVSS v4.0 honestly (collapse impact if server re-checks)
[ ] Mapped to MASVS-AUTH and (verified) Mobile Top 10 M3/M1
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — decisional-biometric bypass, client-trusted auth flags, and OAuth custom-scheme interception as documented classes; cite the specific CVE/report/RFC in a deliverable.
- **FACT: Verify per design** — whether biometrics are cryptographically bound vs decisional, and whether the server re-checks client claims, are the determinative facts; confirm on the actual app/API.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — VERIFIED local-gate bypass = app proceeds without a real biometric; server-auth findings need two own accounts. If only the UI was gated, collapse the CVSS.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-AUTH (mas.owasp.org).
- OWASP MASTG v2.0.0 — authentication & authorization test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M3 Insecure Authentication/Authorization, M1 Improper Credential Usage.
- OAuth 2.0 for Native Apps (PKCE for public clients) — confirm the current RFC/BCP.
- Android Developers — BiometricPrompt + CryptoObject, Keystore key auth.
- Apple — LocalAuthentication, Keychain SecAccessControl / access control flags.
- MITRE ATT&CK for Mobile — credential/local-auth abuse (map technique ID).
