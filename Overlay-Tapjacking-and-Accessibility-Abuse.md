# Overlay, Tapjacking & Accessibility-Service Abuse (Android-centric) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** Another app drawing over / reading / driving the target's UI · **MASVS:** MASVS-PLATFORM · **Mobile Top 10 (2024):** M8 Security Misconfiguration, M3 Insecure Authentication/Authorization *(FACT: verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Input capture / UI overlay / abuse of accessibility *(technique by name; confirm `Txxxx` ID — FACT: Unverified for the specific ID)*
>
> **Severity:** Medium → High — this is the backbone of modern Android banking-malware: an overlay to capture or redirect input (tapjacking) and the **Accessibility Service** as an automation + screen-read primitive. The target app usually doesn't even know it's happening.
>
> **Real-world impact:** A malicious app with overlay permission can draw an invisible or convincing layer over a sensitive screen so the user's taps go somewhere they didn't intend (approving a transfer, granting a permission). An Accessibility Service — granted by a single social-engineered toggle — can **read the screen** and **synthesize gestures**, letting malware auto-approve, exfiltrate on-screen data, and defeat flows that assume only a human is tapping. Testing here is about whether the target app *resists obscured input and a11y automation*, not just its own code.

---

## 🧭 How To Read This Page

**Fundamentals → The Abuse Surface Map → Phase 1 (enumerate) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Hands-On → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** on a multi-app device, the target app does **not** fully own its screen or its input. Another app can **draw over** it (overlay/tapjacking) or, with the Accessibility Service, **observe and drive** it. A sensitive action that assumes "the visible UI is mine and the taps are a human's" is exploitable.

**Why this surface is productive:** overlay and accessibility are *legitimate* platform features (chat heads, screen readers, automation), so malware hides in plain sight. The user grants one scary-looking permission once, socially engineered, and the attacker gets a durable input/stealth primitive. The defense is app-side hardening the target often omits.

**Glossary:**

```
SYSTEM_ALERT_WINDOW   Android "draw over other apps" permission → overlays.
Tapjacking            An overlay intercepts/obscures touches so taps hit the attacker's intent.
filterTouchesWhenObscured  View setting that drops touches received while obscured by an overlay.
Accessibility Service A service that can read the UI tree and dispatch gestures/global actions.
BIND_ACCESSIBILITY_SERVICE  The permission an a11y service declares; user enables it in Settings.
Screen overlay detection  App-side check that an overlay is present during sensitive input.
```

---

## 📖 The Abuse Surface Map (the catalogue)

- **Tapjacking** — transparent/partial overlay over a sensitive button so the user's tap approves something else; target lacks `filterTouchesWhenObscured`/obscured-touch handling.
- **Overlay phishing** — a convincing fake input layer over the real app captures credentials/PAN.
- **Accessibility read** — malicious a11y service scrapes on-screen secrets (balances, OTPs, messages).
- **Accessibility automation** — a11y service dispatches taps/gestures to auto-approve actions, defeating "user must tap" assumptions and even some consent dialogs.
- **Permission-grant abuse** — overlay + a11y used to auto-grant further permissions or dismiss warnings.

---

## 🔍 Phase 1 — Enumerate The Surface

- Identify sensitive confirm/approve screens and input fields (transfers, permission grants, auth).
- Check the target's defenses: does it set `filterTouchesWhenObscured`/handle `FLAG_WINDOW_IS_OBSCURED`? Does it detect active overlays during sensitive input? Does it resist a11y automation (e.g. require biometric/hardware confirm for high-value actions)?
- Note whether sensitive actions rely solely on an on-screen tap with no out-of-band/hardware confirmation.

---

## 🧪 Phase 2 — Proving It Safely

On **your own** throwaway app + test device:

```bash
# Overlay/tapjacking: a throwaway app with SYSTEM_ALERT_WINDOW draws a transparent view over the
# target's confirm button; confirm the target still accepts the tap (no obscured-touch filtering).
# Accessibility: a throwaway a11y service (enabled by you in Settings) reads the target's screen text
# and dispatches a tap on a confirm button; confirm it can auto-approve + scrape on-screen secrets.
adb shell settings get secure enabled_accessibility_services   # inventory enabled services
```

Only ever use services you wrote, on a device you own. Record whether the target's sensitive action was approved through the overlay / a11y automation. **EVIDENCE: VERIFIED** when the target action is driven without a genuine user tap.

---

## 💥 Phase 3 — Impact & Chains

- Tapjacking a "grant permission"/"approve transfer" button → unauthorized action.
- A11y scrape of an OTP + a11y tap to submit → defeats on-device 2FA UX; chain to [`Mobile-to-API-to-Cloud-Chains.md`](Mobile-to-API-to-Cloud-Chains.md).
- Overlay + a11y as the classic banking-trojan kill chain (credential overlay → a11y auto-transfer). Grade the realized outcome.

---

## 🌍 Real-World Incidents

Overlay + Accessibility abuse is the defining technique of major Android banking-trojan families (credential overlays, automated transfers, auto-granting permissions) and has driven repeated OS restrictions on `SYSTEM_ALERT_WINDOW` and accessibility use in the Play Store policy. *(FACT: Likely as a class with extensive public reporting; cite the specific family/advisory and the current policy text in a deliverable — don't assert specifics from memory.)*

---

## 🧰 Tooling & Automation

Custom throwaway overlay + a11y apps (your own), `adb shell settings` (enabled a11y services, overlay perms), MobSF (declared permissions/services), Frida (observe obscured-touch handling). *(FACT: overlay/a11y restrictions are heavily version- and policy-gated — confirm per target API level and current Play policy.)*

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

For **tapjacking a high-value confirm button** (requires a malicious app with overlay permission):

- AV:L, AC:L, AT:P (user is on the sensitive screen; overlay app installed + permission granted), PR:N, UI:P (the user taps, believing it's the real button), VC/VI/VA per the action.
- **Reasoning:** local, needs a co-installed app + a granted overlay permission + the user on the screen — so AV:L / AT:P / UI:P are honest. Impact can be high (money movement) → Medium→High. Don't model as AV:N. *(FACT: confirm required CVSS version; v4.0 current.)*

---

## 🛡️ Remediation

- Set `filterTouchesWhenObscured="true"` (or handle `FLAG_WINDOW_IS_OBSCURED`/`FLAG_WINDOW_IS_PARTIALLY_OBSCURED`) on sensitive views so obscured taps are dropped.
- Detect active overlays during sensitive input and refuse to proceed; warn the user.
- Require **out-of-band / hardware-bound confirmation** for high-value actions (biometric-bound key per [`Authentication-Authorization-and-Biometrics.md`](Authentication-Authorization-and-Biometrics.md), or a server step) so an a11y tap alone can't approve.
- Where justified by the threat model, detect/resist untrusted Accessibility automation (MASVS-RESILIENCE) and minimize sensitive data in the a11y tree.
- Follow current Play policy on `SYSTEM_ALERT_WINDOW` / accessibility use.

---

## 📡 Detection & Logging (defender's view)

Client: flag sensitive actions taken while an overlay is present or while an untrusted a11y service is enabled; require re-confirmation. Server: anomaly-detect rapid, automation-like action sequences; step up auth for high-value actions regardless of the on-device tap.

---

## 🧩 Platform Notes

- **Android:** overlay (`SYSTEM_ALERT_WINDOW`) and accessibility use are increasingly restricted and version-gated; obscured-touch filtering is the core app-side control. *(FACT: confirm per `targetSdk` and current Play policy.)*
- **iOS:** the overlay/a11y-automation model is far more constrained (no equivalent cross-app overlay/a11y-drive primitive); this surface is primarily an **Android** concern. Note the asymmetry in cross-platform reports.

---

## 🧪 Build-a-Lab

A throwaway "bank" app with an approve-transfer button. (1) A throwaway overlay app draws a transparent view over the button — show the tap still lands. (2) A throwaway a11y service reads the screen and taps approve — show auto-approval + scrape. Then harden the bank app: `filterTouchesWhenObscured`, overlay detection, biometric-bound confirmation — and show each primitive now fails.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/overlay-tapjacking/`](labs/overlay-tapjacking/)** — a tap-router simulator shows an obscured tap approving a sensitive action and an a11y automation driving a confirm; fixed = obscured-touch filtering + overlay detection + hardware-bound confirmation. Dummy `CANARY-7F3A`, non-weaponized.

> Your own throwaway apps + test device only. The offline lab models the obscured-touch / a11y-automation decisions; the README gives the real overlay + a11y proof steps (apps you write, device you own).

---

## ✅ Tester's Checklist

```
[ ] Identified sensitive confirm/approve screens
[ ] Tested tapjacking (transparent overlay over a sensitive button)
[ ] Checked filterTouchesWhenObscured / obscured-touch handling
[ ] Tested a11y read + a11y automation against a sensitive action (own service)
[ ] Checked for out-of-band / hardware-bound confirmation on high-value actions
[ ] Graded EVIDENCE; scored CVSS v4.0 with honest AV:L/AT:P/UI:P; graded chains
[ ] Mapped to MASVS-PLATFORM and (verified) Mobile Top 10 category; noted Android/iOS asymmetry
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — overlay/tapjacking and accessibility abuse are the documented backbone of Android banking malware; cite the specific family/advisory + current Play policy in a deliverable.
- **FACT: Verify per target** — overlay/a11y restrictions and obscured-touch behavior are version- and policy-gated; confirm against the target API level and current policy.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — VERIFIED when the target action is driven without a genuine user tap; this is primarily an Android surface.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-PLATFORM / MASVS-RESILIENCE (mas.owasp.org).
- OWASP MASTG v2.0.0 — overlay / tapjacking / accessibility test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M8 Security Misconfiguration, M3 Insecure Authentication/Authorization.
- Android Developers — `filterTouchesWhenObscured`, `SYSTEM_ALERT_WINDOW`, AccessibilityService, Play policy on overlays/accessibility.
- MITRE ATT&CK for Mobile — input capture / UI overlay / abuse of accessibility (map technique ID).
