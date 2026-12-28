# Privacy, Permissions & Data Collection (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** What the app collects, which permissions it holds, and where the data goes · **MASVS:** MASVS-PRIVACY (the group added in 2.1.0) · **Mobile Top 10 (2024):** M6 Inadequate Privacy Controls *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Data collection / access to sensitive device data *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Low → High — a privacy gap is rarely "pop a shell," but it carries **regulatory, contractual, and reputational** weight (GDPR, store policy, sector rules) and, chained with other flaws, becomes a data-breach multiplier. For a consultant this is often where *compliance* meets *offensive findings*.
>
> **Real-world impact:** Apps over-ask for permissions, over-collect identifiers and PII, leak data to third-party SDKs, track across sessions, and expose sensitive info through screenshots, clipboard, and notifications. The offensive job is to show **what is actually collected and sent** (not what the policy claims), map it to the permissions granted, and frame the regulatory/business consequence. This is the privacy counterpart to the storage and supply-chain pages.

---

## 🧭 How To Read This Page

**Fundamentals → The Catalogue → Phase 1 (observe) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** permissions and data collection are a **consent and minimisation** problem. A permission the user granted is not a licence to collect everything, keep it forever, and ship it to third parties. The offensive finding is the gap between **what the app says it does** (privacy policy, store data-safety labels, consent prompts) and **what it actually collects and transmits** — and whether that collection is minimised, consented, and necessary.

**Why this matters to a security consultant:** unlike a classic vuln, the impact is largely **regulatory/contractual** (GDPR, ePrivacy, sector-specific rules, app-store data-safety requirements) plus reputational — and it amplifies breaches (the more collected, the worse any exposure). Because jurisdiction and sector change the answer, **confirm which regime applies** before asserting a compliance consequence; don't assume.

**Glossary:**

```
Dangerous / runtime permission   A permission guarding sensitive data/capability (location, contacts,
                                 camera, mic, SMS, storage) requiring explicit grant.
Over-permissioning   Requesting more than the feature needs (incl. permissions only an SDK wants).
Data minimisation    Collect only what's necessary, keep only as long as needed.
Identifiers          Advertising ID, device IDs, IMEI-class values, fingerprinting signals.
Third-party egress   Data sent to analytics/ad/SDK endpoints (often undisclosed).
ATT / privacy labels iOS App Tracking Transparency + data-safety/privacy nutrition labels.
Leak surfaces        Clipboard, screenshots/app-switcher snapshot, notifications, logs.
```

**The questions:**

```
1. PERMISSIONS: which (dangerous) permissions are requested, and does each map to a real,
   user-visible feature — or only to an SDK / future use / over-collection?
2. COLLECTION & EGRESS: what identifiers/PII are actually gathered and SENT, and to WHOM
   (first-party vs third-party), vs what's disclosed/consented?
3. LEAK SURFACES: clipboard, screenshots, notifications, logs exposing sensitive data.
```

---

## 📖 The Catalogue (what goes wrong)

```
PERMISSIONS
  • Over-permissioning (location/contacts/mic/SMS not tied to a visible feature).
  • Background location / all-the-time access where foreground would do.
  • Permissions requested on behalf of an SDK, not the app's own function.
  • Dangerous permissions declared but unused (surface for abuse / fingerprinting).

COLLECTION & EGRESS
  • Advertising/device IDs + PII collected and sent to third-party SDKs undisclosed.
  • Cross-session/cross-app tracking; fingerprinting to bypass ID resets.
  • Collection beyond the stated purpose / privacy policy / data-safety labels.
  • No/insufficient consent (esp. where a regime requires opt-in before processing).
  • Precise location, contacts, health, or financial data harvested without need.

LEAK SURFACES
  • Sensitive data on the clipboard (cross-app readable).
  • Screenshots / app-switcher snapshot capturing sensitive screens.
  • Sensitive content in notifications on the lock screen.
  • PII in logs / crash reports (→ storage page).
```

---

## 🔍 Phase 1 — Observe What Actually Happens

```
PERMISSIONS
  1. Read the manifest (Android uses-permission) / Info.plist usage-description keys (iOS).
  2. Map each dangerous permission to a user-visible feature; flag ones that map only to an SDK or
     nothing.

COLLECTION & EGRESS (the core of the finding)
  3. Proxy the app (after pinning bypass — → comms page) and record EVERY destination and payload.
  4. Identify identifiers/PII in requests (ad ID, device IDs, email, precise location, contacts).
  5. Separate first-party vs third-party endpoints; note SDKs (→ supply-chain page) and what each
     sends.
  6. Compare actual collection against the privacy policy / store data-safety labels / in-app
     consent — the GAP is the finding.

LEAK SURFACES
  7. Check clipboard use, app-switcher snapshot, lock-screen notifications, and logs for sensitive
     data.
```

---

## 🧪 Phase 2 — Proving It Safely

```
• Use a FRESH TEST PROFILE / device with your own test data (never real third-party PII).
• Capture (proxy) the app sending specific identifiers/PII to specific destinations → EVIDENCE:
  VERIFIED collection + egress (name the fields + endpoints; redact any real values).
• Over-permissioning: show the permission is granted/declared and NOT used by any visible feature
  (static + runtime) → STRONG SIGNAL (hard to prove a negative — state it as such).
• Consent gap: show data sent BEFORE consent / without the opt-in a regime requires → VERIFIED
  behavioural fact; the COMPLIANCE conclusion is FACT-labelled and jurisdiction-dependent.
• Leak surfaces: demonstrate a canary on the clipboard readable by another app, or captured in the
  app-switcher snapshot → VERIFIED.
```

> Keep it to a **test profile and canary data**. The strong, defensible finding is the **captured request** showing a named identifier/field going to a named endpoint — observed behaviour, not inference. Flag the *compliance* consequence as a separate, jurisdiction-dependent FACT, and recommend confirmation with legal/privacy counsel.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — Over-collection → breach multiplier
  The more PII/identifiers collected + stored (→ storage page), the larger any device compromise or
  backend breach; privacy gaps amplify every other finding.

Chain B — Undisclosed third-party egress → regulatory/contractual exposure
  PII/identifiers sent to undisclosed SDKs → GDPR/ePrivacy/sector/app-store violations (confirm the
  applicable regime) → fines, store removal, reputational harm.

Chain C — Fingerprinting → tracking that survives resets
  Device fingerprinting defeats ad-ID reset / ATT → persistent cross-session tracking → privacy harm
  + policy violation.

Chain D — Leak surface → targeted exposure
  Clipboard/snapshot/notification leaks expose sensitive data to a co-resident app or a shoulder-
  surfer/device holder.

Chain E — Permission + IPC → data access
  An over-granted permission reachable via an exported component (→ IPC page) lets another app pull
  that sensitive data.
```

---

## 🌍 Real-World Incidents

```
Undisclosed SDK data collection / over-collection
  Apps and embedded SDKs caught collecting/transmitting identifiers and PII beyond disclosure — and
  regulator actions over it — are well documented. FACT: Likely as a class — cite the specific case/
  enforcement action you use.

Fingerprinting to bypass ID/tracking controls
  Techniques to persist tracking past ad-ID resets / ATT are documented and have drawn enforcement.
  FACT: Likely as a class — confirm the specific case.
```

> Privacy findings lean on specific enforcement actions and research rather than CVEs. Cite the specific case and confirm it; don't assert an enforcement outcome or statistic from memory.

---

## 🧰 Tooling & Automation

```
• Egress capture — Burp/mitmproxy (after pinning bypass); map all destinations + payloads.
• Permission/collection triage — MobSF (permissions, trackers), exodus-style tracker analysis,
  static manifest/plist review.
• Runtime — Frida to watch access to location/contacts/clipboard/identifiers; OS privacy dashboards
  (Android Privacy Dashboard / iOS privacy report) as corroboration.
• Comparison — the app's privacy policy + store data-safety/privacy labels as the "claimed" baseline.
```

> Version-aware: platform privacy controls change fast (scoped storage, ATT, approximate location, privacy dashboards, permission auto-reset) — record OS versions. Proving a permission is *unused* is inherently a STRONG-SIGNAL argument; state it honestly.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain B** (app transmits precise location + contacts + device IDs to undisclosed third-party SDKs, without the consent the applicable regime requires):

```
Vector: CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:N/VA:N/SC:L/SI:N/SA:N

Reasoning:
  AV:N        data egress occurs over the network to remote endpoints.
  AC:L / AT:N normal app use triggers the collection; no special conditions.
  PR:N / UI:N happens in normal operation.
  VC:H        confidentiality of sensitive personal data is the core impact (precise location,
              contacts, identifiers).
  VI/VA:N     no integrity/availability impact to the system itself.
  SC:L        limited subsequent technical impact (the harm is privacy/regulatory, which CVSS
              captures poorly).
```

> EVIDENCE: reasoned, not official. **CVSS under-represents privacy harm** — it scores confidentiality of data but not regulatory/reputational consequence. Report the CVSS *and* a separate, explicit business/regulatory impact statement (jurisdiction + regime, FACT-labelled, "confirm with counsel"). Don't let a modest CVSS understate a serious compliance finding.

---

## 🛡️ Remediation

```
1. Minimise permissions. Request only what a user-visible feature needs; prefer foreground/
   approximate over background/precise; drop permissions SDKs demand but the app doesn't need.
2. Minimise collection + retention. Collect only necessary data; avoid persistent identifiers and
   fingerprinting; set retention limits; don't log PII (→ storage page).
3. Control third-party egress. Inventory SDKs and what they send (→ supply-chain page); remove or
   constrain data-harvesting SDKs; disclose all processors.
4. Consent + transparency. Obtain the consent the applicable regime requires BEFORE processing;
   keep privacy policy + store data-safety/privacy labels accurate and in sync with actual behaviour.
5. Close leak surfaces. Keep sensitive data off the general clipboard (local/expiring); block the
   app-switcher snapshot on sensitive screens; hide sensitive lock-screen notifications.
6. Respect platform privacy. Honour ATT/ad-ID resets; use approximate location where possible;
   follow scoped-storage and permission-reset behaviours.
```

---

## 📡 Detection & Logging (defender's view)

```
• Pre-release privacy review: diff actual egress (proxy) vs declared processors + data-safety labels;
  tracker scan; permission-to-feature justification (MASVS-PRIVACY gate).
• Monitor SDK destinations over time (an SDK update can start new collection).
• Keep the data-safety/privacy labels and privacy policy updated with each release; enforce consent
  gating in code.
```

---

## 🧩 Platform Notes

```
• Android — Privacy Dashboard, approximate location, permission auto-reset, data-safety section
  (Play), scoped storage; declared-but-unused dangerous permissions are a flag.
• iOS — App Tracking Transparency (ATT) for cross-app tracking, privacy nutrition labels, privacy
  report, purpose-string requirements; precise-vs-approximate location; pasteboard access
  notifications.
• Both — store policy + regional law (GDPR/ePrivacy/sector rules) drive the compliance conclusion;
  which regime applies depends on users + data + jurisdiction — confirm per engagement.
```

---

## 🧪 Build-a-Lab

```
• Build an app that collects ad ID + precise location + contacts and sends them to a mock third-
  party endpoint; capture it in the proxy; then minimise permissions, gate on consent, and show the
  egress change.
• Demonstrate a clipboard/app-switcher-snapshot leak with a canary, then apply the fixes.
• OWASP MASTG privacy test cases (MASVS-PRIVACY). FACT: confirm current recommended targets on
  mas.owasp.org.
```

Your own apps/test devices; fresh test profiles + canary data; never capture real third-party PII.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/privacy-permissions/`](labs/privacy-permissions/)** — over-requested permissions + PII to undisclosed third parties before consent → minimize + consent-gate. Dummy `CANARY-7F3A`, non-weaponized.

> **Your own app + test profile.** The strong finding is the *captured request* — observed behaviour, not inference.

**❌ Vulnerable (Android)** — over-permissioning + silent third-party egress:

```xml
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>   <!-- no feature needs it -->
<uses-permission android:name="android.permission.READ_CONTACTS"/>          <!-- SDK wants it, app doesn't -->
```
```kotlin
analyticsSdk.send(mapOf("adId" to adId, "lat" to lat, "lng" to lng))   // BUG: PII to a 3rd party, undisclosed
```

**🎯 Prove it** — capture the egress in a proxy (after pinning bypass) with a fresh test profile:

```bash
# Burp/mitmproxy on your test device → exercise the app → inspect requests:
# POST https://sdk.vendor.test/collect  {"adId":"...","lat":53.34,"lng":-6.26}
# name the FIELDS + the DESTINATION. EVIDENCE: VERIFIED collection+egress. Compare vs the privacy policy/labels = the gap.
```

**✅ Fixed** — minimise permissions + collection, gate on consent, keep labels truthful:

```xml
<!-- drop unused dangerous permissions; prefer ACCESS_COARSE_LOCATION only where a feature needs it -->
```
```kotlin
if (consent.granted) analyticsSdk.send(minimal())   // consent BEFORE processing; no precise location/PII by default
```

> CVSS under-captures privacy harm — report the vector *and* a jurisdiction-specific regulatory/business impact (confirm the regime; advise counsel).

---

## ✅ Tester's Checklist

```
[ ] Listed requested permissions (manifest / Info.plist usage strings) and mapped each to a visible feature
[ ] Flagged over-permissioning / SDK-only / declared-unused dangerous permissions
[ ] Proxied the app; recorded every destination + payload; identified identifiers/PII sent
[ ] Separated first-party vs third-party egress; tied SDKs to what they send (→ supply-chain page)
[ ] Compared actual collection vs privacy policy / store data-safety labels / consent — found the gap
[ ] Checked consent timing (data sent before/without required opt-in)
[ ] Checked leak surfaces: clipboard, app-switcher snapshot, lock-screen notifications, logs
[ ] Used a test profile + canary; redacted any real values
[ ] Graded EVIDENCE (captured egress = VERIFIED; unused-permission = STRONG SIGNAL)
[ ] Reported CVSS v4.0 AND a separate regulatory/business impact (jurisdiction + regime, confirm with counsel)
[ ] Mapped to MASVS-PRIVACY and (verified) Mobile Top 10 M6
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — undisclosed SDK collection, over-collection, and fingerprinting-to-bypass-controls as documented classes with enforcement history; cite the specific case in a deliverable.
- **FACT: Jurisdiction-dependent** — the compliance consequence (GDPR/ePrivacy/sector/store policy) depends on users, data, and jurisdiction; confirm the applicable regime and advise legal/privacy counsel confirmation.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — captured egress is VERIFIED; "permission unused" is a STRONG-SIGNAL argument (proving a negative). CVSS under-captures privacy harm — pair it with an explicit regulatory/business impact statement.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-PRIVACY (mas.owasp.org).
- OWASP MASTG v2.0.0 — privacy test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M6 Inadequate Privacy Controls.
- Android Developers — permissions, Privacy Dashboard, Play Data safety; Apple — ATT, privacy labels, purpose strings.
- Applicable regulations (GDPR / ePrivacy / sector-specific / regional) — confirm the regime per engagement; advise counsel.
- MITRE ATT&CK for Mobile — sensitive-data collection (map technique ID).
- Related: Insecure-Data-Storage · Secrets-and-Mobile-Supply-Chain.
