# Platform Interaction & IPC Abuse (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** How the app exposes itself to other apps and the OS · **MASVS:** MASVS-PLATFORM · **Mobile Top 10 (2024):** M4 Insufficient Input/Output Validation, M8 Security Misconfiguration *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Abuse of inter-process communication / deep-link handling *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Medium → High — this is the classic *local attack surface*: a malicious app (or a crafted link/QR) on the same device drives the target app through exposed components. On a multi-app device, it's one of the most reliable ways in.
>
> **Real-world impact:** Every exported component, deep link, URL scheme, content provider, and pasteboard is a doorway another app — or a web page — can knock on. Mis-scoped, they leak data, trigger privileged actions without auth, or let an attacker-controlled input reach a sensitive sink. This page is how I map and abuse the platform-interaction surface on both OSes.

---

## 🧭 How To Read This Page

**Fundamentals → The Surface Map → Phase 1 (enumerate) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** mobile apps don't run alone. The OS provides IPC so apps cooperate (share, open links, provide data). Each cooperation point the app *exposes* is reachable by **any other app** (or, for deep/universal links and URL schemes, by **web content**). If an exposed entry point performs a sensitive action or returns sensitive data **without checking who's calling or validating the input**, it's a vulnerability.

**Why this surface is so productive:** developers export components to make features work (share sheets, notifications, OAuth redirects, "open in app" links) and forget that *exported = callable by anyone*. The attacker model is a **malicious app the user installed**, or a **malicious web page / QR / link** the user tapped — both extremely realistic.

**Glossary:**

```
ANDROID
  Activity/Service/Receiver/Provider   The four component types; each can be exported.
  exported=true          Component is invokable by other apps (explicit, or implicit via intent-filter).
  Intent / Intent-filter Message + the declaration of which intents a component accepts.
  Deep link / App Link   A URL that opens the app; App Links (verified https) vs custom scheme.
  Content Provider       Structured data interface (content://) — can leak DBs/files if exported.
  PendingIntent          A token granting another app the right to run an intent AS your app — mutability matters.
  Implicit intent        Routed by the system to whoever matches — can be hijacked/eavesdropped.

iOS
  Custom URL scheme      myapp:// — ANY app can invoke it; not owned/verified.
  Universal Link         Verified https link (apple-app-site-association) — the safer form.
  Pasteboard            Cross-app clipboard; general pasteboard is readable by other apps.
  App Extensions / XPC   Inter-process boundaries; share/action extensions, app groups.
```

**The core question per entry point:**

```
1. Is it EXPOSED? (exported component, registered scheme/link, exported provider, shared pasteboard)
2. Does it do something SENSITIVE or return SENSITIVE data?
3. Does it CHECK the caller / VALIDATE the input before doing it?
   If exposed + sensitive + unchecked → finding.
```

---

## 📖 The Surface Map (the catalogue)

```
ANDROID
  • Exported Activities        Launchable by other apps; may skip auth, trust intent extras,
                               or be task-hijacked; WebView activities taking a URL extra = XSS/
                               arbitrary load.
  • Exported Services/Receivers Perform actions on a crafted intent (broadcast injection).
  • Exported Content Providers  content:// read/write; path-traversal, SQLi in selection, file
                               exposure via openFile; grantUriPermissions misuse.
  • Deep links / App Links      Unverified custom schemes any app can fire; App Links need the
                               verified assetlinks.json or they fall back to a chooser.
  • Implicit intents            Sending sensitive data via implicit intent → interceptable.
  • PendingIntent               Mutable PendingIntent handed to another app → intent-redirection.
  • Task hijacking / StrandHogg-style  launchMode/taskAffinity abuse (older Android).

iOS
  • Custom URL schemes          myapp://... invokable by any app; unauth actions, param injection.
  • Universal Links vs scheme   AASA misconfig → links not verified, scheme used instead.
  • Pasteboard                  Sensitive data left on general pasteboard; read by other apps.
  • App extensions / app groups Shared containers leaking data across the boundary.
```

**Recurring failures:** exported WebView activity that loads an attacker-supplied URL; exported provider that returns the app's SQLite/files; deep link that performs a state-changing action (reset password, add payee, change setting) with no auth; mutable `PendingIntent` enabling intent redirection; sensitive data on the general pasteboard; unverified custom scheme used where a Universal Link/App Link should be.

---

## 🔍 Phase 1 — Enumerate The Surface

```
ANDROID
  1. Decompile: apktool/jadx; read AndroidManifest.xml.
  2. List exported components: android:exported + any component with an intent-filter and no
     explicit exported=false. (drozer `app.package.attacksurface`, or MobSF.)
  3. For each: note permissions guarding it (often none), the intent extras it reads, and what
     it does.
  4. Enumerate content providers (drozer `scanner.provider.*`) for path traversal / SQLi / file
     disclosure.
  5. Enumerate deep links / schemes (intent-filters with VIEW/BROWSABLE) and App Link verification.

iOS
  1. Read Info.plist: CFBundleURLTypes (custom schemes), associated-domains (Universal Links).
  2. Check the AASA file hosting / validity for Universal Links.
  3. Map which schemes/links trigger which actions (static + runtime).
  4. Check pasteboard use for sensitive values.
```

---

## 🧪 Phase 2 — Proving It Safely

```
• Build a tiny PROOF app (or use adb/`am` / `xcrun simctl openurl`) to invoke the exposed entry
  point with a benign canary and observe the effect — no third-party victim involved.
    - Android activity:   adb shell am start -n pkg/.Comp --es url "https://canary.example"
    - Android broadcast:  adb shell am broadcast -a com.app.ACTION --es x CANARY
    - Content provider:   adb shell content query --uri content://authority/path
    - iOS scheme:         xcrun simctl openurl booted "myapp://action?x=CANARY"
• Show the sensitive effect: data returned, action performed without auth, attacker URL loaded.
  → EVIDENCE: VERIFIED when you demonstrate the effect; STRONG SIGNAL when you show the component
  is exported + reaches a sink but can't fully trigger it.
• For content providers: dump YOUR OWN app's test data via the provider; redact anything real.
```

> Use a **benign canary** and your own proof app / `am` / `simctl`. You don't need a real malicious app in the store to prove an exported component is abusable — invoking it locally with a marker is the proof. Don't invoke another vendor's app out of scope.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — Malicious app → exported action without auth
  Installed malicious app fires an intent/scheme → target performs a privileged action (add payee,
  change email, toggle setting) with no caller check → account/state change.

Chain B — Exported WebView activity → arbitrary load / XSS / file read
  Exported activity takes a URL extra and loads it in a WebView (esp. with JS bridge / file access)
  → attacker-controlled page runs in the app's WebView (→ WebViews/hybrid page).

Chain C — Exported content provider → data exfil
  content:// returns the app's DB/files to any app → bulk local data theft; path traversal reads
  arbitrary sandbox files.

Chain D — Deep link → auth/CSRF-style action
  A deep link that mutates state, reachable from a web page/QR the user taps → "mobile CSRF".

Chain E — PendingIntent redirection / task hijacking
  Mutable PendingIntent or launchMode abuse → attacker runs intents as the app / overlays UI.

Chain F — Deep link → API
  A link injects a parameter that reaches the backend (IDOR/SSRF-style) (→ API repo).
```

---

## 🌍 Real-World Incidents

```
Exported components / deep-link abuse
  Exported activities, providers, and unauthenticated deep links driving sensitive actions are a
  recurring class in public mobile CVEs and bug-bounty reports. FACT: Likely as a class — cite the
  specific CVE/report you use.

PendingIntent & task-hijacking classes
  Mutable PendingIntent redirection and StrandHogg-style task hijacking are documented technique
  classes. FACT: Likely as a class — confirm the specific advisory and affected Android versions.
```

> IPC abuse is a per-app finding class with many public CVEs; cite the specific one you reference and confirm affected versions. Don't assert a CVE from memory.

---

## 🧰 Tooling & Automation

```
• Android — drozer (attack surface, provider scanners, intent fuzzing), jadx/apktool (manifest +
  code), adb am/content/pm, MobSF; Frida to watch handlers at runtime.
• iOS — plist/AASA review, xcrun simctl openurl, Frida to hook URL-scheme handlers, objection.
• Deep-link fuzzing — enumerate intent-filters/schemes, fuzz parameters into the handler.
```

> Version-aware: Android tightened IPC over releases (implicit-intent/PendingIntent-mutability/
> exported-must-be-explicit on newer APIs) — record the target API level; some classic attacks only
> work below a given level.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain A** (malicious co-installed app → exported activity performs a privileged, state-changing action with no caller check):

```
Vector: CVSS:4.0/AV:L/AC:L/AT:N/PR:N/UI:N/VC:L/VI:H/VA:N/SC:L/SI:H/SA:N

Reasoning:
  AV:L        local — the attacker needs code running on the device (a malicious app) OR, for a
              deep-link variant, the user taps a crafted link (then model UI:A / AV:N-via-web
              and justify it).
  AC:L / AT:N straightforward once the component is known to be exported + unguarded.
  PR:N        the calling app needs no special privilege/permission to invoke an exported component.
  UI:N        for the co-installed-app case; set UI:P/A for the deep-link-tap case.
  VI:H / SI:H integrity of app state / backend state changed (the privileged action).
  VC:L        confidentiality impact depends on the action (raise for data-returning providers).
```

> EVIDENCE: reasoned, not official. **Attack Vector and User Interaction are the swing metrics**: co-installed-malicious-app (AV:L, UI:N) vs deep-link-tap (often UI:P and arguably web-reachable). State clearly which attacker you modelled; a data-exfil content provider pushes VC:H.

---

## 🛡️ Remediation

```
1. Export nothing by default. android:exported=false unless genuinely needed; on newer APIs,
   exported must be explicit — set it deliberately.
2. Guard what must be exported. Require a signature-level/custom permission; verify the caller;
   never trust intent extras — validate/sanitise every input before it reaches a sink.
3. Deep links: authenticate the action. A link must not perform a sensitive/state-changing action
   without a session + (where appropriate) a confirmation; use verified App Links / Universal Links
   (publish assetlinks.json / AASA) rather than raw custom schemes.
4. Content providers: minimise + harden. Don't export unless required; parameterise queries (no
   SQLi), block path traversal in openFile, scope grantUriPermissions tightly.
5. PendingIntent: immutable + explicit. FLAG_IMMUTABLE; explicit intents; avoid handing mutable
   tokens to other apps.
6. iOS: prefer Universal Links over custom schemes; don't put secrets on the general pasteboard
   (use a local/expiring pasteboard); validate scheme parameters.
```

---

## 📡 Detection & Logging (defender's view)

```
• Build-time is where this is caught: static analysis for exported components, unguarded
  providers, mutable PendingIntents, deep links reaching sensitive handlers (MASVS-PLATFORM gate).
• Runtime signals are limited on-device; backend can detect sensitive actions arriving without a
  proper session / out of normal flow (e.g. a "change email" that didn't follow the UI path).
• Validate App Link / Universal Link verification is actually live (AASA/assetlinks reachable).
```

---

## 🧩 Platform Notes

```
• Android — newer APIs force explicit android:exported, default PendingIntent mutability tightened,
  implicit-intent restrictions added; many classic IPC attacks are version-gated — always note the
  minSdk/targetSdk. Content providers remain a rich target.
• iOS — custom schemes are first-come and unverified (any app can claim/invoke); Universal Links
  are the verified path but AASA misconfig silently falls back; pasteboard privacy improved
  (OS notifies on reads) but sensitive copies still leak.
```

---

## 🧪 Build-a-Lab

```
• Build a target app with an exported activity that loads a URL extra in a WebView, and an
  exported provider over a test DB; drive both with adb am/content and a small attacker app.
• iOS: register a custom scheme that performs an action; trigger with simctl openurl; then move it
  behind a Universal Link + session check.
• DIVA / InsecureBankv2 / Android "IPC" crackme-style targets. FACT: confirm current recommended
  targets on mas.owasp.org.
```

Your own apps/test devices; benign canaries; your own proof app — don't invoke out-of-scope apps.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/platform-ipc/`](labs/platform-ipc/)** — an exported component is coerced into a sandbox read → un-export + resource allow-list. Dummy `CANARY-7F3A`, non-weaponized.

> **Your own throwaway app + test device only.** Drive an exported component from `adb`, no attacker app needed.

**❌ Vulnerable (Android)** — an exported activity that loads a caller-supplied URL into a WebView:

```xml
<activity android:name=".WebActivity" android:exported="true">
  <intent-filter><action android:name="android.intent.action.VIEW"/>
    <category android:name="android.intent.category.BROWSABLE"/>
    <data android:scheme="labapp"/></intent-filter></activity>
```
```kotlin
webView.loadUrl(intent.getStringExtra("url"))   // BUG: any app / any link controls the URL
```

**🎯 Prove it** — invoke it locally with a canary URL (a co-installed app or a tapped `labapp://` link does the same):

```bash
adb shell am start -n com.example.lab/.WebActivity --es url "https://canary.example/pwn"
# the WebView loads attacker-controlled content inside the app. EVIDENCE: VERIFIED.
# content provider variant: adb shell content query --uri content://com.example.lab.provider/secrets
```

**✅ Fixed** — don't export; if you must, require a signature permission + validate/allow-list the input:

```xml
<activity android:name=".WebActivity" android:exported="false"/>   <!-- default-closed -->
```
```kotlin
val url = intent.getStringExtra("url") ?: return
if (Uri.parse(url).host !in ALLOWED_HOSTS) return   // never load arbitrary caller input
```

> Exposed + sensitive + unchecked = finding. Deep links that *change state* must require a session + confirmation.

---

## ✅ Tester's Checklist

```
[ ] Listed all exported Activities/Services/Receivers/Providers (manifest + drozer/MobSF)
[ ] For each: noted guarding permission (usually none), intent extras read, and the sink reached
[ ] Scanned content providers for path traversal / SQLi / file disclosure
[ ] Enumerated deep links / custom schemes / Universal-App Link verification state
[ ] Checked for mutable PendingIntents and task-hijack (launchMode/taskAffinity) on older targets
[ ] iOS: reviewed CFBundleURLTypes, associated-domains, AASA validity, pasteboard use
[ ] Proved abuse with am/simctl/proof-app + a canary; showed the sensitive effect
[ ] Noted target API level (many attacks are version-gated)
[ ] Graded EVIDENCE; scored CVSS v4.0 with explicit AV/UI (co-app vs deep-link-tap)
[ ] Mapped to MASVS-PLATFORM and (verified) Mobile Top 10 category
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — exported-component / deep-link / provider abuse and PendingIntent/task-hijack as documented classes with many public CVEs; cite the specific one in a deliverable.
- **FACT: Verify per target** — Android IPC hardening is version-gated (explicit-exported, PendingIntent mutability, implicit-intent limits); confirm against the target's API level.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — VERIFIED when the sensitive effect is demonstrated locally; AV/UI are the swing CVSS metrics — state the attacker modelled.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-PLATFORM (mas.owasp.org).
- OWASP MASTG v2.0.0 — platform interaction / IPC test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M4 Insufficient Input/Output Validation, M8 Security Misconfiguration.
- Android Developers — exported components, PendingIntent mutability, App Links verification, content providers.
- Apple — Universal Links / associated domains, custom URL schemes, pasteboard.
- drozer / MobSF documentation.
- MITRE ATT&CK for Mobile — IPC / deep-link abuse (map technique ID).
