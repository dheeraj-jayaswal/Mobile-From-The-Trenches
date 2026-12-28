# Deep Links, App Links & URL-Scheme Hijacking (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** How the app is reached by links, QR codes, and other apps · **MASVS:** MASVS-PLATFORM · **Mobile Top 10 (2024):** M4 Insufficient Input/Output Validation, M8 Security Misconfiguration *(FACT: verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** URI/deep-link abuse, delivery via link *(technique by name; confirm `Txxxx` ID per engagement — FACT: Unverified for the specific ID)*
>
> **Severity:** Medium → High — a link is the lowest-friction remote trigger into an app. A hijacked scheme or an unverified deep link turns "user taps a link" into "attacker drives a privileged in-app action or steals a redirect token."
>
> **Real-world impact:** Deep links are the seam between the web and the app. If the app trusts the *origin* of a link it shouldn't, or trusts *parameters* carried in a link, an attacker gets a remote, one-tap primitive: steal OAuth redirect codes, force navigation to an attacker-controlled WebView, auto-fill and submit, or invoke an action with no re-auth. This is distinct from exported-component abuse — here the caller is a **link or QR**, often delivered off-device.

---

## 🧭 How To Read This Page

**Fundamentals → The Link Surface Map → Phase 1 (enumerate) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Hands-On → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** a link that opens an app is an *untrusted, remotely-deliverable input*. Two things decide whether it's safe: (1) can an attacker **own or intercept** the link route (scheme hijacking / unverified links), and (2) does the app **trust the link's parameters** without validation.

**Why this surface is productive:** custom URL schemes (`myapp://`) are **first-come-or-shared** — any app can register the same scheme, and there is no ownership proof. Verified links (Android **App Links** with `assetlinks.json`; iOS **Universal Links** with `apple-app-site-association`) fix the *origin* problem — but only if verification is actually enforced, and they say nothing about *parameter* trust.

**Glossary:**

```
Custom URL scheme   myapp://path?token=... — no ownership verification; hijackable.
Android App Link    Verified https:// link via /.well-known/assetlinks.json (autoVerify).
iOS Universal Link  Verified https:// link via apple-app-site-association (AASA).
Intent redirection  App forwards an attacker-supplied intent/URL to an internal component or WebView.
Redirect interception OAuth/SSO redirect to a custom scheme captured by a co-installed malicious app.
Deferred deep link  A link resolved after install (SDK-mediated) — extra trust/injection surface.
```

---

## 📖 The Link Surface Map (the catalogue)

- **Scheme hijacking** — malicious app registers the same `myapp://` scheme and receives links (incl. OAuth redirect codes) intended for the target.
- **Unverified / mis-verified links** — `android:autoVerify` missing or `assetlinks.json` / AASA misconfigured, so the link falls back to a chooser or a custom scheme an attacker can win.
- **Parameter trust** — link carries `?url=`, `?next=`, `?token=`, `?id=` that the app loads/acts on without validation (open redirect into a WebView, forced navigation, IDOR by link).
- **Intent redirection (Android)** — the app extracts an `Intent`/URI from the link and `startActivity`/loads it, reaching internal (non-exported) components or file URIs.
- **Deferred deep links** — attribution SDKs resolve a link post-install; spoofable source → injected parameters.

---

## 🔍 Phase 1 — Enumerate The Surface

- Pull declared schemes, hosts, and auto-verify flags.
  - Android: `aapt dump badging app.apk | grep -i scheme`; inspect `AndroidManifest.xml` intent-filters for `android:scheme`, `android:host`, `android:autoVerify="true"`.
  - iOS: `CFBundleURLTypes` (custom schemes) and `com.apple.developer.associated-domains` (Universal Links) in the entitlements/Info.plist.
- Fetch the verification files: `https://<host>/.well-known/assetlinks.json` (Android) and `https://<host>/.well-known/apple-app-site-association` (iOS). Confirm they list the app's package/Team ID and the paths claimed.
- Map which deep-link paths reach **sensitive actions** (login, payment, settings, WebView load) and which **parameters** they consume.

---

## 🧪 Phase 2 — Proving It Safely

On **your own** throwaway app + test device:

```bash
# Android — fire a deep link as an unprivileged caller
adb shell am start -a android.intent.action.VIEW -d "myapp://pay?to=attacker&amt=100"
# Register a second throwaway app with the SAME custom scheme and confirm the chooser/Steal happens
# iOS Simulator — open a URL
xcrun simctl openurl booted "myapp://pay?to=attacker&amt=100"
```

Demonstrate (a) a second app can receive the scheme, and (b) a parameter reaches a sensitive sink (e.g. a WebView `loadUrl` or an action without re-auth). Record the exact link and the resulting effect. **EVIDENCE: VERIFIED** only when the effect is shown locally.

---

## 💥 Phase 3 — Impact & Chains

- **OAuth redirect theft:** app uses a custom scheme as the OAuth `redirect_uri`; a co-installed app registers the same scheme and captures the `code` → account takeover. Chain with [`secrets-supply-chain`](Secrets-and-Mobile-Supply-Chain.md) if the client also holds a static secret.
- **WebView pivot:** `?url=` loads attacker content in a bridged WebView → see [`WebViews-and-Hybrid-Apps.md`](WebViews-and-Hybrid-Apps.md) for the bridge read.
- **Mobile→API→cloud:** a link-forced authenticated action hitting a BOLA endpoint → [`Mobile-to-API-to-Cloud-Chains.md`](Mobile-to-API-to-Cloud-Chains.md). Grade the **chain**, not the single link.

---

## 🌍 Real-World Incidents

Deep-link / scheme-hijack and intent-redirection classes have many public CVEs and bug-bounty writeups across major apps (OAuth code theft via custom scheme; `autoVerify` gaps; intent-redirection to internal components). *(FACT: Likely as a class; cite the specific CVE/writeup in a deliverable — do not assert a specific ID from memory.)*

---

## 🧰 Tooling & Automation

`adb`/`am`, `xcrun simctl openurl`, drozer (Android IPC + link fuzzing), MobSF (manifest/entitlement review), Frida (observe link handlers), a proxy (observe OAuth redirects). *(FACT: tool flags change across versions — confirm against current docs.)*

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

For **OAuth redirect-code theft via custom-scheme hijack** (a co-installed malicious app required):

- AV:**L** (local — a malicious app on-device wins the scheme), AC:L, AT:P (user taps the SSO link), PR:N, UI:P.
- Realized impact (account token): high on the API's confidentiality → treat VC/VI as High for the chain.
- **Reasoning:** the *trigger* is a user tap and the *precondition* is a co-installed app, so AV:L / AT:P / UI:P are the honest metrics — don't inflate to AV:N. The impact is high, so the chain lands Medium→High depending on what the stolen token unlocks. **Score the realized chain and show the vector.** *(FACT: compute in the version the program requires; CVSS v4.0 is current — confirm the required version.)*

---

## 🛡️ Remediation

- Prefer **verified links** (App Links with a correct `assetlinks.json`; Universal Links with a correct AASA) over custom schemes for anything sensitive; set `android:autoVerify="true"` and verify the host actually serves the file.
- **Never** use a custom URL scheme as an OAuth `redirect_uri`; use verified links or the system auth tab (Custom Tabs / `ASWebAuthenticationSession`) with PKCE.
- **Validate every link parameter** — allow-list hosts/paths, reject `url=`/`next=` that aren't first-party, never pass link data straight to a WebView or an `Intent`.
- Re-authenticate / confirm for sensitive actions reached by link; don't treat "opened by link" as authorization.
- Block **intent redirection**: never extract and launch an attacker-supplied `Intent`/URI.

---

## 📡 Detection & Logging (defender's view)

Log inbound deep-link routes with source where available; alert on sensitive actions invoked immediately after a link open with no interactive step; monitor for multiple apps claiming the same scheme (where observable); server-side, detect OAuth `code` redemption from unexpected clients.

---

## 🧩 Platform Notes

- **Android:** App Links verification is version-gated and can silently fall back if `assetlinks.json` is wrong; `autoVerify` only covers the hosts declared. Implicit intents and intent redirection remain common. *(FACT: confirm behavior for the target `targetSdk`.)*
- **iOS:** Universal Links are only as strong as the AASA file and associated-domains entitlement; custom schemes have **no** ownership guarantee. `ASWebAuthenticationSession` is the supported SSO path.

---

## 🧪 Build-a-Lab

A throwaway app that registers `myapp://` with a `pay`/`login` path consuming parameters; a second throwaway app registering the same scheme to demonstrate interception; a minimal OAuth flow using the custom scheme as the redirect to show code theft; then the fixed build using Universal/App Links + parameter allow-listing + Custom Tabs/`ASWebAuthenticationSession`.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/deep-link-hijacking/`](labs/deep-link-hijacking/)** — an unverified scheme lets a malicious app intercept a link carrying an OAuth code, and an unvalidated `url=` parameter reaches a WebView; fixed = verified App/Universal Links + parameter allow-list. Dummy `CANARY-7F3A`, non-weaponized.

> Your own throwaway apps + test device/emulator only. The offline lab models the route-resolution and parameter-trust decisions; the README gives the real `adb`/`simctl` proof steps.

---

## ✅ Tester's Checklist

```
[ ] Enumerated custom schemes + verified-link hosts (manifest / Info.plist / entitlements)
[ ] Fetched assetlinks.json / AASA and confirmed they match the app + claimed paths
[ ] Tested a second app claiming the same custom scheme (interception)
[ ] Checked OAuth redirect_uri — custom scheme = finding
[ ] Fuzzed link parameters into sensitive sinks (WebView, Intent, actions)
[ ] Tested intent redirection into internal components
[ ] Graded EVIDENCE; scored CVSS v4.0 with honest AV/AT/UI; graded the chain
[ ] Mapped to MASVS-PLATFORM and (verified) Mobile Top 10 category
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — scheme hijacking, unverified-link fallback, intent redirection, and OAuth-via-scheme theft are well-documented classes with public CVEs; cite the specific one in a deliverable.
- **FACT: Verify per target** — App Links / Universal Links verification and intent-redirection mitigations are version- and config-gated; confirm against the target.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — VERIFIED when the link effect is demonstrated locally; AV/AT/UI are the swing CVSS metrics — state the attacker model (co-installed app vs pure link tap).

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-PLATFORM (mas.owasp.org).
- OWASP MASTG v2.0.0 — deep link / URL scheme / WebView test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M4 Insufficient Input/Output Validation, M8 Security Misconfiguration.
- Android Developers — App Links verification (`assetlinks.json`, `autoVerify`), intent redirection guidance, Custom Tabs.
- Apple — Universal Links / associated domains, `ASWebAuthenticationSession`, custom URL schemes.
- MITRE ATT&CK for Mobile — URI/deep-link abuse (map technique ID).
