# WebViews & Hybrid Apps (React Native / Flutter / Cordova / Capacitor) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Web content and JS bridges running inside the native app · **MASVS:** MASVS-PLATFORM (+ MASVS-CODE) · **Mobile Top 10 (2024):** M4 Insufficient Input/Output Validation, M8 Security Misconfiguration *(FACT: Verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Abuse of embedded web content / JS interface *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Medium → Critical — a WebView is a browser embedded in the app, often wired to **native capabilities via a JS bridge**. When attacker-controlled web content reaches a WebView that exposes native functions (file, camera, contacts, or arbitrary method invocation), web XSS becomes **native code/data access**. Hybrid frameworks add their own bridge and a readable JS/Dart bundle.
>
> **Real-world impact:** Hybrid and WebView-heavy apps are everywhere. The danger is the **bridge**: `@JavascriptInterface` methods, `WKScriptMessageHandler`, Cordova/Capacitor plugins, React Native native modules. If the WebView loads untrusted content (remote URL, deep-link-supplied URL, injected response) and the bridge is reachable, the web layer drives the native layer. This page is how I map the web↔native boundary, find where untrusted content meets a powerful bridge, and prove the escalation safely.

---

## 🧭 How To Read This Page

**Fundamentals → The Catalogue → Phase 1 (map the bridge) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** a WebView is a **trust boundary** between web content and native capability. Native security assumes the app's own code calls native functions; a JS bridge lets **whatever runs in the WebView** call them too. So the whole question is: *can attacker-influenced content end up in a WebView that exposes a bridge, and what can that bridge do?* If untrusted content + a powerful, unvalidated bridge meet, you have web-to-native escalation.

**Why hybrid raises the stakes:** React Native, Flutter, Cordova, and Capacitor ship a large JS/Dart layer and a generic native bridge. The JS bundle is often **trivially readable** (exposing logic, endpoints, secrets — → reversing page), and the bridge exposes device capabilities to the JS layer by design. A single injection point (deep-link URL into a WebView, an XSS in rendered content, a MITM'd response where pinning is weak) can pivot straight into native functions.

**Glossary:**

```
WebView            Embedded browser: Android WebView / iOS WKWebView (UIWebView is dead/insecure).
JS bridge          Mechanism letting JS call native: Android addJavascriptInterface
                   (@JavascriptInterface), iOS WKScriptMessageHandler / evaluateJavaScript.
Hybrid framework   Cordova/Capacitor (WebView + plugins), React Native (JS ↔ native modules),
                   Flutter (Dart ↔ platform channels; renders via its own engine, not a WebView).
file:// access     WebView settings allowing local file read (allowFileAccess*, loadFileURL) → can
                   expose sandbox files to script.
Mixed/remote content  WebView loading http:// or attacker-influenced URLs/HTML.
```

**The questions:**

```
1. Does the WebView load UNTRUSTED or attacker-influenceable content? (remote, deep-link URL,
   injected/MITM'd response, user-rendered HTML)
2. What does the BRIDGE expose? (specific safe methods, or broad/native/arbitrary capability?)
3. Are WebView settings DANGEROUS? (JS on + file access on + remote content; addJavascriptInterface
   on < secure API levels; open shouldOverrideUrlLoading)
```

---

## 📖 The Catalogue (what goes wrong)

```
BRIDGE EXPOSURE
  • addJavascriptInterface exposing powerful/native methods to any loaded content (pre-API-17 all
    public methods were exposed → RCE-class; still risky if content is untrusted).
  • WKScriptMessageHandler / evaluateJavaScript round-tripping untrusted input to native actions.
  • Cordova/Capacitor plugins or React Native native modules callable from injected JS.
  • Bridge methods that take a path/URL/command and act on it without validation.

WEBVIEW CONFIG
  • setJavaScriptEnabled(true) + loads remote/attacker-influenced content.
  • allowFileAccess / allowFileAccessFromFileURLs / allowUniversalAccessFromFileURLs → local file
    read / cross-origin from file://.
  • Loading http:// content or following attacker-controlled redirects; no URL allow-list in
    shouldOverrideUrlLoading.
  • Exported activity that takes a URL extra and loads it in a WebView (→ IPC page).

HYBRID-SPECIFIC
  • Readable JS/Dart bundle leaking logic/endpoints/secrets (→ reversing page).
  • Client-side auth/entitlement decided in JS (→ auth page).
  • intent:// / custom-scheme handling in the WebView enabling navigation to native components.
  • Deep link → loads a URL → XSS/JS injection → bridge call.
```

---

## 🔍 Phase 1 — Map The Web↔Native Boundary

```
STATIC
  1. Decompile (jadx/Hopper) and find WebView creation + settings: setJavaScriptEnabled,
     addJavascriptInterface, allowFileAccess*, loadUrl/loadDataWithBaseURL,
     shouldOverrideUrlLoading; iOS WKWebView config + WKScriptMessageHandler / userContentController.
  2. Enumerate bridge surface: every @JavascriptInterface method / message handler / Cordova-
     Capacitor plugin / RN native module — note what each does (file, device, network, exec).
  3. Hybrid bundle: extract and read the JS/Dart (often unminified) for endpoints, secrets,
     client-side logic, and how it calls the bridge.
  4. Find injection points: does the WebView load remote content, a deep-link-supplied URL, or
     content that includes user/attacker data (XSS)? Is TLS/pinning weak (→ comms page) so a MITM
     can inject?

DYNAMIC
  5. Drive the WebView with a controlled page (local HTML, or via a deep link / exported activity)
     and call the bridge from JS with a benign payload.
```

---

## 🧪 Phase 2 — Proving It Safely

```
• WEB→NATIVE via bridge: load YOUR controlled page in the WebView (via a deep link / exported
  activity / local file) and call a bridge method with a benign CANARY — e.g. have JS invoke a
  native file-read on a canary file you planted and return it to the page → EVIDENCE: VERIFIED
  web content can drive native capability. Don't read real user data — use a planted canary.
• XSS→bridge: if the WebView renders attacker-influenceable content, inject a benign script that
  calls the bridge and show it executes → VERIFIED injection reaches native.
• file:// read: show the WebView (with file access on) reading a canary sandbox file via script →
  VERIFIED local file disclosure.
• MITM→inject: where pinning is weak, inject a benign script into a response and show it runs in
  the WebView (→ comms page) → VERIFIED the remote-content path is attacker-reachable.
```

> Prove the pivot with a **benign canary** (a planted file, a no-op native call that echoes a marker). Demonstrating that *your* page can invoke a native bridge method is the finding — you don't need to exfiltrate a real user's files or contacts.

---

## 💥 Phase 3 — Impact & Chains

```
Chain A — Untrusted content → bridge → native data/file access
  Remote/injected content in a WebView with a file/device bridge → read sandbox files, access
  device capabilities, exfil local data.

Chain B — Deep link → WebView load → XSS → bridge
  Exported activity / deep link supplies a URL (→ IPC page) → WebView loads it → XSS → bridge
  call → native action; a link/QR the user taps becomes native code execution.

Chain C — MITM → script injection → bridge
  Weak pinning (→ comms page) lets an AitM inject script into WebView content → bridge → native.

Chain D — addJavascriptInterface RCE-class (legacy / untrusted content)
  Broad JS interface + untrusted content → reflection-based method access → code execution
  (classic on old API levels; still serious if content is untrusted).

Chain E — Hybrid bundle → secrets/logic → wider attack
  Readable JS/Dart reveals endpoints/secrets/auth logic (→ reversing/secrets pages) → backend/API
  attack (→ API repo).
```

---

## 🌍 Real-World Incidents

```
addJavascriptInterface / WebView bridge abuse
  WebView JS-bridge exposure (notably the historic addJavascriptInterface reflection RCE on older
  Android) and file-access misconfig are long-documented classes. FACT: Likely as a class — cite
  the specific CVE/report you use (and the affected API levels).

Hybrid framework plugin/bridge issues
  Cordova/Capacitor/React Native bridge and deep-link-to-WebView issues appear in public CVEs and
  bug bounties. FACT: Likely as a class — confirm the specific advisory.
```

> WebView/bridge issues are a per-app class with many public CVEs (and strong API-level dependence). Cite the specific one and confirm affected versions; don't assert a CVE from memory.

---

## 🧰 Tooling & Automation

```
• Static — jadx/apktool/Hopper for WebView config + bridge surface; bundle extraction for hybrid
  (read the JS/Dart); MobSF flags WebView misconfig.
• Dynamic — Frida to hook WebView/bridge methods and watch JS↔native calls; a controlled test page
  (local HTML) to exercise the bridge; Burp/mitmproxy (after pinning bypass) to inject into remote
  content.
• Injection delivery — deep links / exported activities (→ IPC page) to get a URL into the WebView.
```

> Version-aware: WebView/bridge behaviour is strongly tied to OS/API level and framework version — record them; several classic WebView attacks are version-gated.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain B** (deep link loads an attacker URL in a WebView that exposes a native file-read bridge → local data disclosure):

```
Vector: CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:P/VC:H/VI:L/VA:N/SC:H/SI:L/SA:N

Reasoning:
  AV:N        the malicious URL/page is delivered over the network/web (link, QR, message).
  AC:L / AT:P low complexity; Present precondition = the WebView loads the supplied URL + bridge
              reachable.
  PR:N        no app privileges needed.
  UI:P        the victim taps the crafted link (passive interaction).
  VC:H        bridge-driven read of sandbox files/device data → high confidentiality impact.
  VI:L / SC:H limited integrity change; subsequent systems = the local data the bridge can reach.
```

> EVIDENCE: reasoned, not official. The swing metrics are **UI** (does the victim tap a link, or is it co-resident/MITM?) and the **bridge's power** (file/device read → VC:H; a method that performs privileged actions → VI:H). A WebView loading only trusted first-party content with a narrow bridge is low — score the *reachability of untrusted content* × *bridge capability*.

---

## 🛡️ Remediation

```
1. Don't load untrusted content in a bridged WebView. Load only trusted, first-party HTTPS content;
   enforce a strict URL allow-list in shouldOverrideUrlLoading / navigation delegates; no http://.
2. Minimise and validate the bridge. Expose the fewest, narrowest native methods; validate every
   argument (no raw path/URL/command); never expose generic file/exec/device capability to the web
   layer; on Android require API 17+ semantics and avoid broad addJavascriptInterface with untrusted
   content.
3. Lock WebView settings. Disable file access (allowFileAccess / *FromFileURLs /
   allowUniversalAccessFromFileURLs = false) unless strictly needed; JS off where not required;
   WKWebView (never the deprecated UIWebView).
4. Treat deep-link-supplied URLs as hostile. Never load an externally-supplied URL into a bridged
   WebView without validation (→ IPC page).
5. Enforce TLS/pinning on WebView traffic (→ comms page) so content can't be injected via MITM.
6. Server is still the authority. Don't let JS decide auth/entitlement; protect the hybrid bundle's
   secrets by not shipping them (→ reversing/secrets pages).
```

---

## 📡 Detection & Logging (defender's view)

```
• Build-time/review is primary: static checks for addJavascriptInterface with untrusted content,
  file-access flags, JS enabled + remote/attacker-influenced loads, missing URL allow-list,
  deprecated UIWebView (MASVS-PLATFORM/CODE gate).
• Backend: detect bridge-driven actions that didn't follow a genuine app flow; enforce server-side
  authz so a web→native pivot still can't exceed the user's real permissions.
• Pin WebView traffic and alert on content-injection anomalies where feasible.
```

---

## 🧩 Platform Notes

```
• Android — addJavascriptInterface exposed ALL public methods pre-API-17 (reflection RCE); @Javascript-
  Interface annotation required from 17+; WebView is the embedded browser; watch file-access flags
  and shouldOverrideUrlLoading allow-listing.
• iOS — use WKWebView (UIWebView is removed/insecure); bridge via WKScriptMessageHandler /
  userContentController; evaluateJavaScript round-trips; validate message payloads.
• Flutter — renders via its own engine (not a system WebView) unless the app embeds a WebView
  plugin; bridge is the platform channel — enumerate channels; the Dart bundle is still analysable.
• React Native / Cordova / Capacitor — generic native bridge + plugins; the JS bundle is usually
  readable; enumerate exposed modules/plugins and how injected JS could reach them.
```

---

## 🧪 Build-a-Lab

```
• Build an app with a WebView that (a) loads a deep-link-supplied URL and (b) exposes a native
  file-read bridge; from a controlled page, call the bridge to read a canary file; then lock
  settings + validate the bridge + allow-list URLs and show the pivot dies.
• Repeat with a hybrid (Cordova/Capacitor/RN) plugin bridge; extract and read the JS bundle.
• OWASP MASTG WebView/platform test cases + community vulnerable hybrid apps. FACT: confirm current
  recommended targets on mas.owasp.org.
```

Your own apps/test devices; benign canaries; your own controlled pages — don't target third-party content.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/webviews-hybrid/`](labs/webviews-hybrid/)** — a JS bridge + no URL allow-list lets an attacker page read the sandbox → drop the file bridge + first-party allow-list. Dummy `CANARY-7F3A`, non-weaponized.

> **Your own app + controlled test page.** Show web content driving a native bridge — the web↔native pivot.

**❌ Vulnerable (Android)** — a JS bridge exposing a native file read, in a WebView that loads untrusted content:

```kotlin
webView.settings.javaScriptEnabled = true
webView.addJavascriptInterface(object { @JavascriptInterface
    fun readFile(p: String) = File(p).readText() }, "nativeBridge")   // BUG: native capability to the web layer
webView.loadUrl(intent.getStringExtra("url"))                         // BUG: loads caller-supplied content
```

**🎯 Prove it** — point it at your controlled page that calls the bridge for a canary file:

```bash
adb shell am start -n com.example.lab/.WebActivity --es url "https://you.example/poc.html"
# poc.html:  <script>document.body.innerText = nativeBridge.readFile('/data/data/com.example.lab/files/canary.txt')</script>
# => the page reads a sandbox file via the native bridge. EVIDENCE: VERIFIED web→native.
```

**✅ Fixed** — load only trusted content, remove/narrow the bridge, validate args, lock settings:

```kotlin
webView.settings.allowFileAccess = false
// no addJavascriptInterface with untrusted content; if a bridge is needed, expose the FEWEST,
// narrowest methods and validate every arg; enforce a strict URL allow-list before loadUrl().
```

> Hybrid (RN/Flutter/Cordova/Capacitor): the JS/Dart bundle is often readable and exposes the same bridge — enumerate every plugin/module.

---

## ✅ Tester's Checklist

```
[ ] Found all WebViews + settings (JS enabled, file access, UIWebView vs WKWebView, URL handling)
[ ] Enumerated the bridge surface (@JavascriptInterface / WKScriptMessageHandler / plugins / RN modules) and what each does
[ ] Determined whether untrusted/attacker-influenceable content can reach a bridged WebView (remote/deep-link/XSS/MITM)
[ ] Extracted + read the hybrid JS/Dart bundle for secrets/endpoints/client-side logic
[ ] Proved web→native with a controlled page + benign canary (e.g. bridge file-read of a planted file)
[ ] Checked file:// access and cross-origin-from-file flags
[ ] Checked deep-link→WebView URL loading and shouldOverrideUrlLoading allow-listing
[ ] Noted API level / framework version (several WebView attacks are version-gated)
[ ] Graded EVIDENCE; CVSS v4.0 reasoned (UI + bridge power as swing metrics)
[ ] Mapped to MASVS-PLATFORM/CODE and (verified) Mobile Top 10 M4/M8
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — addJavascriptInterface/WebView-bridge abuse, file-access misconfig, and hybrid plugin/deep-link-to-WebView issues as documented classes; cite the specific CVE/report + affected API levels in a deliverable.
- **FACT: Verify per target** — WebView/bridge behaviour is strongly API-level and framework-version dependent (e.g. pre-/post-API-17 addJavascriptInterface); confirm against the target.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — proof is a controlled page invoking a native bridge method (VERIFIED); score by reachability of untrusted content × bridge capability; UI and bridge power are the swing CVSS metrics.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-PLATFORM, MASVS-CODE (mas.owasp.org).
- OWASP MASTG v2.0.0 — WebView / platform interaction test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M4 Insufficient Input/Output Validation, M8 Security Misconfiguration.
- Android Developers — WebView, addJavascriptInterface, WebView settings/file access.
- Apple — WKWebView, WKScriptMessageHandler (and UIWebView deprecation).
- Cordova / Capacitor / React Native / Flutter security documentation.
- MITRE ATT&CK for Mobile — embedded web content / JS interface abuse (map technique ID).
