# Secrets & Mobile Supply Chain (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Credentials shipped in the app, and the third-party code it depends on · **MASVS:** MASVS-CODE (dependencies) + MASVS-STORAGE (credential handling) · **Mobile Top 10 (2024):** M1 Improper Credential Usage, M2 Inadequate Supply Chain Security *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Supply-chain compromise / embedded credentials *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Medium → Critical — a single live key in a shipped binary can hand over the backend or cloud; a malicious/vulnerable SDK runs with the app's full permissions and reach. Both issues scale badly: the key is the same in every install, and the SDK sits in thousands of apps.
>
> **Real-world impact:** Mobile apps are assembled from SDKs — analytics, ads, crash reporting, auth, payments, maps — each shipping code and often phoning home. Two failures dominate: **secrets baked into the app** (API/cloud keys, signing material, third-party tokens) recoverable by trivial decompilation, and a **supply chain** (SDKs, native libs, build pipeline) that introduces vulnerable or hostile code with the app's privileges. This page covers finding embedded secrets and assessing the dependency/SDK surface.

---

## 🧭 How To Read This Page

**Fundamentals → The Catalogue → Phase 1 (find) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** the app is a **public bundle of your code plus other people's code**. Anything secret inside it isn't secret (→ reversing page), and every SDK you include runs inside your app with your permissions, your data, and your network reach. So two questions matter: *what credentials can I pull out of the binary?* and *what does the third-party code I shipped actually do and can reach?*

**Why secrets-in-app is so common:** developers embed keys "to call the service" — but a mobile app is a public client; a key in a public client is a public key. Many such keys are *backend/cloud* keys (not meant for clients at all), or third-party keys (maps, payments, push) that enable abuse/billing fraud. **Severity depends on the key's scope**, which is why you confirm what each key can do.

**Why supply chain is rising (M2 is new in 2024):** apps pull dozens of SDKs; a compromised, abandoned, or over-privileged SDK is a direct path into every app that ships it — and the SDK inherits the app's granted permissions and sees its data.

**Glossary:**

```
Embedded secret    Key/token/cert in the binary, resources, assets, or hybrid bundle.
Key scope          What the key can do (read-only analytics vs admin backend/cloud).
SDK / dependency   Third-party library bundled into the app (Gradle/CocoaPods/SPM/npm for hybrid).
Transitive dep     A dependency of a dependency — often invisible to the developer.
SBOM               Software Bill of Materials — the inventory of components + versions.
Over-privileged SDK An SDK that collects/sends more than its function needs (data exfil by design).
Build-pipeline risk Compromise of the CI/signing/publishing path (→ CICD repo).
```

**The questions:**

```
1. SECRETS: what keys/tokens/certs are in the binary/resources/bundle, and WHAT CAN EACH DO?
   (client-scoped & intended? or backend/cloud/admin that should never ship?)
2. SUPPLY CHAIN: what SDKs/libs (+ transitive) ship, at what versions, with what known CVEs, and
   what do they collect/send and reach with the app's permissions?
```

---

## 📖 The Catalogue (what goes wrong)

```
EMBEDDED SECRETS
  • Backend/cloud keys (AWS/GCP/Azure) in the app → direct backend/cloud access (→ Cloud repo).
  • Third-party service keys (maps, payments, push, SMS) → abuse / billing fraud / quota theft.
  • Signing keys / keystores / provisioning material committed into the app or repo.
  • API base-URLs/admin/staging endpoints, feature flags, debug toggles.
  • Secrets in strings/resources/assets, BuildConfig, Info.plist, or the hybrid JS bundle.
  • "Encrypted" secrets whose key is also in the app (→ crypto/reversing pages).

SUPPLY CHAIN (M2)
  • Known-vulnerable SDK/lib versions (CVEs) shipped unpatched.
  • Over-privileged / data-harvesting SDKs (ad/analytics) exfiltrating PII by design.
  • Malicious / typosquatted / compromised dependency (incl. transitive).
  • Abandoned/unmaintained libs; native .so from untrusted sources.
  • Build-pipeline/signing compromise injecting code (→ CICD-Goat repo).
```

---

## 🔍 Phase 1 — Find It

```
SECRETS
  1. Decompile (jadx/apktool/Hopper) + extract resources/assets + hybrid bundle (→ reversing page).
  2. Scan for secrets: trufflehog/gitleaks-style over decompiled sources + `strings` on native
     libs; grep for AKIA|AIza|sk_live|bearer|api[_-]?key|secret|BEGIN .*PRIVATE KEY|firebaseio.
  3. For each hit: identify the SERVICE and TEST THE SCOPE safely against a resource you own /
     a benign read — is it client-intended or a backend/cloud/admin key?

SUPPLY CHAIN
  4. Inventory dependencies: Android (Gradle/AAR, bundled .so), iOS (CocoaPods/Carthage/SPM),
     hybrid (package.json/pubspec). Build an SBOM.
  5. Map versions → known CVEs (OSV / vendor advisories / dependency scanners).
  6. Assess SDK behaviour: what permissions it needs, what it collects, where it sends data
     (observe with the proxy after pinning bypass — → comms page).
```

---

## 🧪 Phase 2 — Proving It Safely

```
• SECRET → show the extracted key (REDACT: first/last 4 + length) and demonstrate scope with a
  single benign, read-only call against a resource YOU own or a harmless metadata/identity call
  (e.g. an AWS sts:GetCallerIdentity equivalent) → EVIDENCE: VERIFIED the key is live + its scope.
  Never run destructive/costly calls or touch another tenant.
• SUPPLY CHAIN (vuln SDK) → show the shipped version + the matching CVE (FACT: Verified against a
  primary advisory) and, where safe, that the vulnerable code path is reachable → VERIFIED vs
  STRONG SIGNAL depending on reachability.
• OVER-PRIVILEGED SDK → capture (proxy) the SDK sending PII/identifiers off-device and name the
  destination → VERIFIED data egress (use a test profile; redact).
• Grade FACT (the CVE/key-scope claim) SEPARATELY from EVIDENCE (whether you proved exploitation).
```

> Prove a key by a **single benign read-only call** that confirms it's live and shows its scope — never a destructive or billable action, never against someone else's tenant. Rotate-worthy findings are proven by identity, not by abuse.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — Embedded cloud key → cloud compromise
  AWS/GCP/Azure key in the app → authenticate to the backend/cloud directly (→ Cloud repo:
  Secrets-In-Cloud / IAM) → data access, no app or user needed.

Chain B — Third-party key → abuse / billing fraud
  Maps/SMS/payments key → quota theft, fraudulent charges, service abuse billed to the vendor.

Chain C — Vulnerable SDK → device/app compromise
  Known-vulnerable lib (e.g. a parsing/native CVE) reachable with attacker input → code exec / data
  access inside the app's sandbox and permissions.

Chain D — Malicious / compromised SDK → mass compromise
  A hostile or backdoored SDK ships in the app → runs with app permissions → exfiltrates data from
  every install (supply-chain class-break).

Chain E — Build-pipeline compromise → signed malware
  CI/signing compromise injects code into the legitimately-signed app (→ CICD repo).

Chain F — Secret → wider API attack
  An embedded API token/endpoint opens the backend for BOLA/BFLA testing (→ API repo).
```

---

## 🌍 Real-World Incidents

```
Hardcoded cloud/service keys in apps
  Large-scale scans repeatedly find live cloud and third-party keys in published Android/iOS apps.
  FACT: Likely as a class — cite the specific study/report you use.

Malicious / compromised mobile SDKs
  Ad/analytics SDKs caught harvesting excessive data, and compromised/backdoored SDKs shipped in
  many apps, are documented. FACT: Likely as a class — cite the specific campaign/advisory.

Mobile build/supply-chain compromise
  Supply-chain compromises reaching mobile builds are documented (tie to CI/CD security).
  FACT: Likely as a class — confirm the specific incident.
```

> These are classes with specific public cases/CVEs. Cite the exact one you reference and confirm it; don't assert a CVE, key, or statistic from memory.

---

## 🧰 Tooling & Automation

```
• Secret scanning — trufflehog / gitleaks over decompiled sources; `strings` on native libs; MobSF
  secret detection as leads.
• Dependency / SBOM — dependency scanners + OSV/advisory lookups; CycloneDX SBOM generation;
  for hybrid, npm/yarn audit, pub/pod audits.
• Behaviour — Burp/mitmproxy (after pinning bypass) to see what SDKs send and where; Frida to watch
  SDK calls.
• Key validation — service-specific read-only/identity calls (benign) to confirm scope.
```

> Version-aware: record each component + version and the advisory source/date for every CVE. Confirm CVEs against a primary advisory (NVD/vendor) this session — a scanner match is a lead, not a verified fact.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain A** (a live, broadly-scoped cloud key recovered from the shipped app):

```
Vector: CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:H/SI:H/SA:H

Reasoning:
  AV:N        the key is used remotely against cloud/backend APIs.
  AC:L / AT:N anyone can download + decompile the public app; no special conditions.
  PR:N / UI:N the binary is public; no privileges or victim interaction.
  VC/VI/VA:H  a broadly-scoped cloud key → full read/write/availability impact on the account.
  SC/SI/SA:H  subsequent systems = whatever the key's scope reaches.
```

> EVIDENCE: reasoned, not official. **Score by the key's actual scope**, which you must confirm — a read-only analytics key is Low/Medium; an admin cloud key is Critical. For supply-chain findings, score the *reachable* vulnerability (a CVE in an unreachable code path is lower; verify reachability). Keep the CVSS (reasoned) and the CVE's own score (if any, FACT-labelled) distinct.

---

## 🛡️ Remediation

```
1. No secrets in the client. Backend/cloud/admin keys must never ship in an app; use per-session
   short-lived tokens from your backend; keep third-party secrets server-side and proxy the call,
   or use client-scoped keys with tight restrictions (referrer/package/API limits) where a client
   key is unavoidable.
2. Rotate anything found. Treat every key recovered from a binary as compromised; rotate + restrict
   scope immediately.
3. Own your supply chain. Maintain an SBOM; pin + regularly update dependencies; scan for known
   CVEs in CI; remove abandoned/over-privileged SDKs; vet new SDKs' data practices.
4. Constrain SDKs. Minimise granted permissions; monitor what each SDK sends; prefer reputable,
   maintained SDKs; isolate where possible.
5. Harden the build/signing pipeline. Protect signing keys (never in-repo/in-app), secure CI,
   verify artifact integrity (→ CICD repo).
6. Secret scanning as a gate. Block builds that contain detectable secrets (MASVS-CODE/STORAGE).
```

---

## 📡 Detection & Logging (defender's view)

```
• CI gates: secret scanning of the built artifact + dependency CVE scanning + SBOM diffing on every
  release (MASVS-CODE).
• Backend/cloud: detect use of a key from outside your infrastructure, anomalous API usage, and
  usage patterns consistent with a leaked client key; alert + rotate.
• Monitor SDK egress destinations; watch third-party advisories for shipped components; third-party-
  store monitoring for repackaged clones carrying malicious SDKs.
```

---

## 🧩 Platform Notes

```
• Android — secrets hide in BuildConfig, res/values, assets/, and native .so; Gradle/AAR + bundled
  natives are the dependency surface; split-APK/AAB must be merged to scan fully.
• iOS — Info.plist, embedded resources, and the decrypted binary; CocoaPods/Carthage/SPM for
  dependencies; frameworks embedded in the app bundle.
• Hybrid — the JS bundle frequently contains keys/endpoints in near-plaintext (→ reversing page);
  npm/pub dependency trees add a large transitive surface.
```

---

## 🧪 Build-a-Lab

```
• Build an app with a hardcoded (your own, scoped, revocable) cloud key + a known-vulnerable SDK
  version; recover the key by decompiling, confirm scope with a benign identity call, then move the
  secret server-side and update the SDK; show both findings close.
• Generate an SBOM for a sample app and map it against OSV.
• OWASP MASTG code/dependency test cases. FACT: confirm current recommended targets on
  mas.owasp.org.
```

Your own apps/test devices; revocable test keys; benign read-only validation; never touch another tenant or run billable/destructive calls.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/secrets-supply-chain/`](labs/secrets-supply-chain/)** — a hardcoded cloud key + a flagged SDK → runtime token broker + patched, SBOM-tracked deps. Dummy `CANARY-7F3A`, non-weaponized.

> **Your own app + revocable test key.** Prove a key by a *benign read-only* identity call — never a destructive/billable one.

**❌ Vulnerable** — a cloud key shipped in the app + an outdated dependency:

```properties
# BuildConfig / resources — BUG: backend-scoped key in a public client
CLOUD_KEY=FAKE-AKIA-LAB-EXAMPLE
```
```gradle
dependencies { implementation("com.example:parser:1.2.3") }   // BUG: version with a known CVE (verify!)
```

**🎯 Prove it** — scan the built artifact, then confirm key SCOPE harmlessly; map deps to advisories:

```bash
jadx -d out app-release.apk && gitleaks detect --source out/ --no-git   # => CLOUD_KEY hit
# confirm it's live + its scope with a read-only identity call (never a billable/destructive action):
aws sts get-caller-identity          # FACT: VERIFIED key is live + its scope
# dependencies: build an SBOM and check each version against OSV/NVD (FACT: verify every CVE)
```

**✅ Fixed** — secret off the client; pin + patch + scan dependencies:

```kotlin
val token = api.getScopedShortLivedToken()   // per-session, from your backend; rotate the leaked key NOW
```
```gradle
implementation("com.example:parser:1.4.1")   // patched; CI secret-scan + dependency-CVE gate on every build
```

> Score by the key's actual scope (read-only analytics key = Low; admin cloud key = Critical). Keep the reasoned CVSS separate from any CVE's own score.

---

## ✅ Tester's Checklist

```
[ ] Decompiled + extracted resources/assets/hybrid bundle; scanned for secrets (tools + manual)
[ ] For each secret: identified the service and CONFIRMED SCOPE with a benign read-only call; redacted
[ ] Built a dependency inventory/SBOM (incl. transitive + native libs) with versions
[ ] Mapped versions → known CVEs; VERIFIED each CVE against a primary advisory (FACT-labelled)
[ ] Assessed SDK behaviour: permissions, data collected, egress destinations (proxy)
[ ] Checked for signing keys / keystores / provisioning material shipped or in-repo
[ ] Proved supply-chain findings by reachability where safe; graded EVIDENCE vs FACT separately
[ ] Scored CVSS v4.0 by the key's actual scope / the reachable vuln (reasoned), kept distinct from CVE score
[ ] Mapped to MASVS-CODE/STORAGE and (verified) Mobile Top 10 M1/M2
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — hardcoded cloud/service keys in apps, over-privileged/malicious SDKs, and mobile build-supply-chain compromise as documented classes; cite the specific study/advisory in a deliverable.
- **FACT: Verify per finding** — every key's scope and every SDK CVE must be confirmed this session against a primary source before it's stated as fact; a scanner match is a lead.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-numbering not asserted; confirm per engagement.
- **EVIDENCE note** — prove a key by a benign read-only identity call (VERIFIED scope); score by scope/reachability; keep the reasoned CVSS separate from any CVE's own score.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-CODE, MASVS-STORAGE (mas.owasp.org).
- OWASP MASTG v2.0.0 — code quality / dependency test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M1 Improper Credential Usage, M2 Inadequate Supply Chain Security.
- OSV.dev / NVD / vendor advisories (confirm each CVE + affected versions).
- CycloneDX (SBOM); Android Gradle / CocoaPods / SPM dependency docs.
- MITRE ATT&CK for Mobile — supply-chain / embedded credentials (map technique ID).
- Related: Cloud-From-The-Trenches (Secrets-In-Cloud) · CICD-Goat-Vapt-Writeup · API-From-The-Trenches.
