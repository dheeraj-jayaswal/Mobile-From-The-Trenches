# Cryptography Misuse (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** How the app uses (and misuses) cryptography · **MASVS:** MASVS-CRYPTO (+ MASVS-STORAGE for key handling) · **Mobile Top 10 (2024):** M10 Insufficient Cryptography (+ M1 Improper Credential Usage for key handling) *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Weakness in cryptographic implementation / key exposure *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Low → High — crypto almost never fails because the *algorithm* is broken; it fails because of **how it's used**: a key stored next to the ciphertext, a hardcoded/derivable key, ECB mode, a static IV, a homegrown scheme. The severity is set by *what the broken crypto was protecting* and whether the key is recoverable.
>
> **Real-world impact:** Apps encrypt tokens, PII, and local databases and call it "protected." If the key lives in the binary, in the sandbox beside the ciphertext, or is derived from something an attacker knows, the "encryption" is reversible obfuscation. This page is how I find crypto misuse, prove it by **decrypting a canary**, and rate it by the sensitivity of what it guarded — without overclaiming "weak cipher" where the real issue is key management.

---

## 🧭 How To Read This Page

**Fundamentals → The Misuse Catalogue → Phase 1 (find) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** cryptography is only as strong as its **key management and mode of use**. AES-256 with the key hardcoded in the APK is worthless; AES in ECB mode leaks structure; a static IV breaks semantic security; a homegrown cipher is a liability. On mobile the recurring failure is **the key**: where does it come from, where does it live, and can an attacker who has the device/binary recover it? If yes, the cipher strength is irrelevant.

**Why this is subtle:** scanners flag "MD5 used" or "DES used" and call it a day, but the high-impact finding is usually **key recoverability** or a **mode/IV mistake** that lets you decrypt real data. Conversely, "MD5 used for a non-security cache key" may be a non-issue. Judge by *purpose and consequence*, not the algorithm name alone.

**Glossary:**

```
Symmetric (AES)    One key encrypts+decrypts; key handling is everything.
Mode (ECB/CBC/GCM) How a block cipher processes data; ECB leaks patterns, GCM gives AEAD.
IV / nonce         Per-message randomness; reuse/static values break confidentiality/integrity.
KDF (PBKDF2/scrypt/Argon2)  Derives a key from a password; weak/no salt/low iterations = brittle.
AEAD               Authenticated encryption (e.g. AES-GCM) — confidentiality + integrity.
Keystore/Keychain  OS/hardware-backed key storage; keys should live here, not in files/consts.
Hardcoded/derivable key  Key in the binary or derived from device ID/const → attacker-recoverable.
```

**The questions per crypto use:**

```
1. WHAT is being protected, and how sensitive is it?
2. WHERE does the KEY come from and live? (hardcoded? sandbox beside ciphertext? Keystore/
   Keychain, hardware-backed?)
3. Is the SCHEME sound? (modern cipher, AEAD/correct mode, random per-message IV, strong KDF,
   no homegrown crypto, secure RNG)
```

---

## 📖 The Misuse Catalogue

```
KEY MANAGEMENT (the usual high-impact ones)
  • Hardcoded key/IV in the binary (→ reversing page) — same across all installs.
  • Key derived from a constant / device ID / package name → attacker reproduces it.
  • Key stored in the sandbox next to the ciphertext → "encryption" = obfuscation (→ storage page).
  • Key not in Keystore/Keychain / not hardware-backed where it should be.

SCHEME / MODE
  • ECB mode (pattern leakage); static/predictable IV; nonce reuse (esp. GCM/CTR — catastrophic).
  • Homegrown/"custom" encryption; XOR "encryption"; Base64 mistaken for encryption.
  • No integrity (encrypt-without-authenticate) → padding-oracle / bit-flipping exposure.

ALGORITHM / PRIMITIVE
  • Deprecated/broken primitives for security use: DES/3DES, RC4, MD5/SHA-1 for signatures/
    password hashing.
  • Weak password hashing (fast hash, no/low iterations, no salt) instead of PBKDF2/scrypt/Argon2.
  • Insecure RNG (java.util.Random / predictable seeds) for keys/tokens/IVs.
  • TLS/cert crypto issues → covered on the comms/pinning page.
```

---

## 🔍 Phase 1 — Find It

```
STATIC
  1. Decompile (jadx/apktool/Hopper) and locate crypto calls:
     Cipher.getInstance(...) (Android — check the transformation string, e.g. "AES/ECB/..."),
     SecretKeySpec / IvParameterSpec sources, MessageDigest, SecureRandom vs Random,
     CryptoKit / CommonCrypto (iOS).
  2. Trace the KEY: hardcoded constant? derived from a known value? read from a sandbox file?
     or generated/stored in Keystore/Keychain?
  3. Check mode + IV: ECB? static IV? IV stored predictably? GCM nonce reuse?
  4. Check hashing/KDF: MD5/SHA-1 for security? PBKDF2 iterations/salt? fast hash for passwords?

DYNAMIC
  5. Hook crypto at runtime (Frida — see the runtime page) to capture the ACTUAL key, IV, and
     plaintext the app uses — the fastest way to confirm key source + decrypt data.
TRIAGE
  • MobSF/Semgrep crypto rules for leads; then confirm the key source and consequence by hand.
```

---

## 🧪 Phase 2 — Proving It Safely

```
• Store a CANARY through the app (a unique marker in a field the app encrypts at rest), then:
    - recover the key (hardcoded/derivable/sandbox, or dumped via a Frida crypto hook) and
    - decrypt the canary offline → EVIDENCE: VERIFIED that the "encryption" is reversible by
      someone with the device/binary.
• ECB/static-IV: demonstrate pattern leakage / identical ciphertext for identical plaintext on
  your own test data → VERIFIED mode weakness.
• Weak KDF/hash for passwords: show parameters (fast hash / low iterations / no salt) from the
  code → STRONG SIGNAL (crackability), or demonstrate on test hashes → VERIFIED.
• Judge consequence: decrypting a canary is the proof; don't decrypt real user data to make the
  point — redact anything real that appears.
```

> The clean proof is **decrypt-the-canary**: recover the key by the app's own method and decrypt a marker you planted. That shows the scheme protects nothing against a device/binary holder, without touching real user data.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — Recoverable key → at-rest decryption → data/token theft
  Hardcoded/sandbox/derivable key → decrypt stored tokens/PII (→ storage page) → API replay /
  account takeover.

Chain B — Same key everywhere → systemic break
  A single hardcoded key shared across all installs → one extraction compromises every user's
  local data (class-break, not per-user).

Chain C — No integrity → tamper
  Encrypt-without-authenticate → bit-flipping / padding-oracle to alter protected data or forge
  values the app trusts.

Chain D — Weak password hashing → credential compromise
  If the app (or its backend, via the same codebase) hashes passwords with a fast/unsalted hash →
  offline cracking at scale.

Chain E — Predictable RNG → token/key prediction
  Insecure RNG for session/reset tokens or keys → prediction/forgery (ties to auth/API).
```

---

## 🌍 Real-World Incidents

```
Hardcoded keys & homegrown crypto
  Mobile audits routinely find hardcoded symmetric keys, ECB mode, static IVs, and "custom"
  encryption protecting sensitive data. FACT: Likely as a class — cite the specific report/CVE.

Weak password hashing / predictable RNG
  Fast/unsalted password hashing and insecure RNG for security tokens are long-documented classes.
  FACT: Likely as a class — confirm the specific case you cite.
```

> Crypto misuse is a per-app class with public CVEs; cite the specific one and confirm it. Don't assert a CVE or a "N% of apps" statistic from memory.

---

## 🧰 Tooling & Automation

```
• Static — jadx/apktool/Hopper/Ghidra to read crypto calls + key sources; MobSF & Semgrep crypto
  rulesets for leads; grep for Cipher.getInstance|ECB|SecretKeySpec|IvParameterSpec|MD5|SHA1|
  PBKDF2|Random.
• Dynamic — Frida crypto hooks (capture key/IV/plaintext at runtime — see runtime page).
• Offline — openssl / small Python scripts to decrypt the canary once key+mode+IV are known;
  hashcat/john to demonstrate weak-KDF crackability on test hashes.
```

> Version-aware: record platform crypto API versions; defaults and provider behaviour shift per OS release (e.g. default Cipher transformations/providers). The decisive step — tracing the key source — is manual.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain A** (symmetric key hardcoded in the app; protects stored session tokens; recoverable → decrypt → ATO):

```
Vector: CVSS:4.0/AV:P/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:N/SC:H/SI:H/SA:N

Reasoning:
  AV:P        realistic precondition is possession of the device/backup to read the ciphertext
              (the KEY is public via the binary). Use AV:N where the ciphertext is remotely
              reachable; justify the choice.
  AC:L / AT:N anyone can extract the key from the binary; decryption is trivial once data is held.
  PR:N / UI:N no privileges / victim interaction.
  VC:H / VI:H decrypted tokens → full account read + write via the API.
  SC:H / SI:H subsequent systems = the backend the token unlocks.
```

> EVIDENCE: reasoned, not official. **Score by what the crypto protected and whether the key is recoverable** — not by the algorithm name. "MD5 used" for a non-security purpose is Informational; a hardcoded key guarding session tokens is High. The Attack Vector hinges on where the ciphertext lives (device vs remote) — be explicit.

---

## 🛡️ Remediation

```
1. Keys in the OS keystore, never in the app. Android Keystore (hardware-backed/StrongBox where
   available) / iOS Keychain + Secure Enclave; never hardcode, never derive from constants/device
   IDs, never store beside the ciphertext.
2. Use vetted libraries, not homegrown crypto. Prefer platform crypto (Android Keystore,
   CryptoKit) or a reputable library (e.g. Tink); don't invent schemes.
3. Correct modes & AEAD. AES-GCM (or another AEAD) for confidentiality + integrity; never ECB;
   random per-message IV/nonce (never static, never reused — nonce reuse in GCM is catastrophic).
4. Strong KDFs & hashing. PBKDF2/scrypt/Argon2 with proper salt + cost for password-derived keys;
   never fast/unsalted hashes for passwords; SHA-256+ for integrity (not MD5/SHA-1).
5. Secure RNG. SecureRandom / platform CSPRNG for keys, IVs, tokens — never java.util.Random.
6. Minimise what you encrypt locally at all. The best-protected local secret is the one you don't
   store — keep sensitive data server-side where possible (→ storage page).
```

---

## 📡 Detection & Logging (defender's view)

```
• Build-time is where this is caught: static crypto linting (MobSF/Semgrep/MASTG-aligned) for
  ECB, static IV, hardcoded keys, weak hashes/KDFs, insecure RNG — as a release gate (MASVS-CRYPTO).
• Runtime/on-device detection is minimal; backend mitigations (short token TTL, server-side
  re-auth) limit the value of any decrypted token.
• Treat any key found in a binary as compromised and rotate it; inventory where each key lives.
```

---

## 🧩 Platform Notes

```
• Android — watch the Cipher transformation string (a bare "AES" historically defaulted to ECB on
  some providers — specify AES/GCM/NoPadding); use Keystore-generated keys, hardware-backed where
  available; SecureRandom for keys/IVs.
• iOS — CryptoKit (AEAD, modern) is preferred over raw CommonCrypto; Keychain + Secure Enclave for
  keys; SecRandomCopyBytes for RNG.
• Both — key provenance is the crux: a Keystore/Keychain/Secure-Enclave-bound key that never
  leaves hardware is the strong design; everything else risks recovery on a compromised device.
```

---

## 🧪 Build-a-Lab

```
• Build an app that AES-ECB-encrypts a token with a hardcoded key; recover the key by decompiling,
  decrypt the canary; then migrate to a Keystore/Keychain-bound AES-GCM key with random IV and show
  the offline decryption fails.
• Demonstrate ECB pattern leakage on an image/structured blob; demonstrate GCM nonce-reuse impact
  on test data.
• OWASP MASTG crypto test cases + crackmes. FACT: confirm current recommended targets on
  mas.owasp.org.
```

Your own apps/test devices; canaries not real data; decrypt only what you planted.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/crypto-misuse/`](labs/crypto-misuse/)** — hardcoded key + ECB pattern leakage → hardware-bound key + random-nonce authenticated encryption. Dummy `CANARY-7F3A`, non-weaponized.

> **Your own app.** The crux is *key provenance + mode*, not the algorithm name. Prove it by decrypting a canary.

**❌ Vulnerable (Android)** — AES-ECB with a hardcoded key (so the "encryption" is reversible obfuscation):

```kotlin
val key = SecretKeySpec("1234567890123456".toByteArray(), "AES")   // BUG: hardcoded key
val c = Cipher.getInstance("AES/ECB/PKCS5Padding")                 // BUG: ECB leaks structure
c.init(Cipher.ENCRYPT_MODE, key); val ct = c.doFinal("CANARY-7F3A".toByteArray())
```

**🎯 Prove it** — recover the key from the binary (→ reversing lab) and decrypt the canary offline:

```bash
# key is in the APK; same key everywhere → class-break. Decrypt the stored blob:
python3 -c "from Crypto.Cipher import AES; import base64; \
k=b'1234567890123456'; print(AES.new(k,AES.MODE_ECB).decrypt(base64.b64decode(open('blob.b64').read())))"
# => CANARY-7F3A...  EVIDENCE: VERIFIED the scheme protects nothing against a binary/device holder.
```

**✅ Fixed** — AES-GCM (AEAD), random IV, key generated in and never leaving the Android Keystore:

```kotlin
val key = keystoreAesGcmKey("lab")                 // hardware-backed where available; never in code
val c = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE, key) }
// store Base64(c.iv) + Base64(ct); never reuse an IV/nonce. Offline decryption now fails.
```

> Judge by what the crypto protected × key recoverability. "MD5 for a cache key" = Informational; "hardcoded key guarding tokens" = High.

---

## ✅ Tester's Checklist

```
[ ] Located all crypto uses (Cipher/SecretKeySpec/MessageDigest/SecureRandom; CryptoKit/CommonCrypto)
[ ] Traced each KEY's source + storage (hardcoded / derivable / sandbox / Keystore-Keychain, HW-backed?)
[ ] Checked mode (ECB?), IV (static/reused?), AEAD/integrity, GCM nonce reuse
[ ] Checked hashing/KDF (MD5/SHA-1 for security? PBKDF2/scrypt/Argon2 params? salt?) and RNG (Random vs CSPRNG)
[ ] Proved by decrypting a CANARY with the recovered key (or dumped via Frida); redacted real data
[ ] Judged severity by WHAT was protected + key recoverability, not the algorithm name
[ ] Graded EVIDENCE; CVSS v4.0 reasoned with an explicit Attack Vector (ciphertext location)
[ ] Mapped to MASVS-CRYPTO / MASVS-STORAGE and (verified) Mobile Top 10 M10/M1
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — hardcoded keys, ECB/static-IV, homegrown crypto, weak password hashing, insecure RNG as documented classes; cite the specific CVE/report in a deliverable.
- **FACT: Verify per platform** — default Cipher transformations/providers and crypto-API behaviour change per OS release; confirm the actual behaviour.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — proof is decrypt-the-canary; grade by consequence + key recoverability, not algorithm name. Attack Vector depends on where the ciphertext lives.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-CRYPTO (mas.owasp.org).
- OWASP MASTG v2.0.0 — cryptography test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M10 Insufficient Cryptography.
- Android Developers — Keystore, Cipher/JCA providers, SecureRandom; Google Tink.
- Apple — CryptoKit, Keychain & Secure Enclave, SecRandomCopyBytes.
- MITRE ATT&CK for Mobile — cryptographic weakness / key exposure (map technique ID).
