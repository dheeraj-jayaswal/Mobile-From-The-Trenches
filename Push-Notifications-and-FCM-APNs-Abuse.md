# Push Notifications & FCM/APNs Abuse (Android & iOS) — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** The push channel — tokens, payloads, and the actions they trigger · **MASVS:** MASVS-PLATFORM, MASVS-PRIVACY · **Mobile Top 10 (2024):** M8 Security Misconfiguration, M6 Inadequate Privacy Controls, M3 Insecure Authentication/Authorization *(FACT: verify category mapping on the OWASP MAS site per engagement)* · **MITRE ATT&CK Mobile:** Delivery/C2 via push / data exposure *(technique by name; confirm `Txxxx` ID — FACT: Unverified for the specific ID)*
>
> **Severity:** Low → High — ranges from lock-screen content leakage (Low–Medium) to a push payload that triggers a privileged client action with no server-side authorization (High).
>
> **Real-world impact:** Push is a server-to-device channel the app often under-secures. Three problems recur: sensitive content shown on the **lock screen** (shoulder-surf / notification-history leak); **registration tokens** (FCM/APNs) that can be harvested or hijacked so notifications are redirected or spoofed; and client **handlers that act on payload fields** (deep-link, "mark paid", "approve") as if the payload were trusted and authorized. The fix is minimal payloads, server-side authorization for any action, and treating the push token like the routing identifier it is — not a secret and not an authorizer.

---

## 🧭 How To Read This Page

**Fundamentals → The Push Surface Map → Phase 1 (enumerate) → Phase 2 (prove safely) → Phase 3 (impact & chains) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Platform notes → Build-a-Lab → Hands-On → Checklist → FACT summary → References.**

---

## 🟢 Start Here — Fundamentals

**The one idea:** a push message is *untrusted input delivered to a privileged handler*, and the push *token* is a *routing identifier*, not an authenticator. Security failures come from trusting the payload (content on the lock screen, actions from fields) or mishandling the token (harvest/hijack/spoof).

**Why this surface is productive:** push plumbing (FCM/APNs) is bolted on late, handlers are written to "just work", and tokens flow through backends and analytics SDKs where they leak. A payload field that drives a client action is a remote trigger; a leaked token lets an attacker send to that device.

**Glossary:**

```
FCM / APNs            Firebase Cloud Messaging (Android/cross) / Apple Push Notification service.
Registration token    Per-app-install identifier the server targets; NOT a secret, NOT an authorizer.
Data vs notification message  FCM "data" payloads invoke app handler code; "notification" payloads display.
Silent / background push  Wakes the app to run code with no UI — extra handler-trust surface.
Server key / provider auth  The credential that lets a backend send pushes (must stay server-side).
Lock-screen visibility  Whether notification content shows on the lock screen / in history.
```

---

## 📖 The Push Surface Map (the catalogue)

- **Lock-screen leakage** — OTPs, balances, message bodies shown on the lock screen or persisted in notification history.
- **Token harvest/leak** — registration token logged, sent to third parties, or exposed via an API, letting an attacker target the device.
- **Payload-driven action** — handler treats `data` fields as trusted: opens an attacker-chosen deep link, marks state, or triggers an action with no server re-check.
- **Spoofed/unauthenticated sender** — client doesn't verify the push originated from the legitimate backend (where the design allows verification).
- **Provider-key exposure** — the FCM server key / APNs provider credential embedded in the app or leaked, letting anyone send pushes as the app.

---

## 🔍 Phase 1 — Enumerate The Surface

- Capture the registration token flow: where it's generated, stored, sent, and whether it appears in logs/analytics/third-party egress.
- Inspect notification channels/categories and lock-screen visibility settings for sensitive notifications.
- Map the push handler: which `data` fields it reads and what actions they drive (deep link, state change, silent work).
- Check for any embedded provider credential (FCM server key / APNs key) in the app.

---

## 🧪 Phase 2 — Proving It Safely

On **your own** throwaway app + test project:

```bash
# Observe the registration token (logcat / your own handler) and where it egresses (proxy).
adb logcat | grep -i token
# Send a crafted DATA payload to YOUR test device via YOUR FCM project and observe the handler:
#   does a payload field drive a deep link / action with no server authorization?
# Show a sensitive notification and check the lock screen + notification history.
```

Use only your own FCM/APNs project and your own device. Record whether a payload field triggers a
client action and whether sensitive content is lock-screen-visible. **EVIDENCE: VERIFIED** when a payload
drives an action or a secret is read off the lock screen.

---

## 💥 Phase 3 — Impact & Chains

- Payload `deep_link` field → forced navigation into the WebView/deep-link surface → chain to [`Deep-Links-and-URL-Scheme-Hijacking.md`](Deep-Links-and-URL-Scheme-Hijacking.md).
- Payload "action" field processed without server authorization → unauthorized state change → chain to [`Mobile-to-API-to-Cloud-Chains.md`](Mobile-to-API-to-Cloud-Chains.md).
- OTP on the lock screen + a11y/notification-read → 2FA bypass → chain to [`Overlay-Tapjacking-and-Accessibility-Abuse.md`](Overlay-Tapjacking-and-Accessibility-Abuse.md). Grade the realized chain.

---

## 🌍 Real-World Incidents

Embedded FCM server keys (letting anyone push to an app's users), lock-screen OTP leakage, and
payload-driven client actions are recurring findings in mobile assessments and bug-bounty reports. *(FACT: Likely as a class; cite the specific writeup/advisory in a deliverable — don't assert specifics from memory.)*

---

## 🧰 Tooling & Automation

Your own FCM/APNs console or provider API (send test payloads to your device), `adb logcat`, a proxy (token egress), MobSF (embedded keys, exported receivers), Frida (observe the push handler). *(FACT: console/API and payload semantics change — confirm against current FCM/APNs docs.)*

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

For **a payload field driving a privileged client action with no server authorization** (attacker can send to a harvested token):

- AV:**N** (the push is delivered over the network to the device) **but** AT:P / PR depends on obtaining a valid token + the ability to send (provider key or an exposed send path); UI:N if the action is silent.
- **Reasoning:** AV:N is defensible *because push is a network-delivered trigger*, but be honest about the precondition (a way to send to that token). If sending requires a leaked provider key, say so; if the client re-checks server-side, impact collapses. Score the realized outcome and state the sending precondition explicitly. *(FACT: confirm required CVSS version; v4.0 current.)*

---

## 🛡️ Remediation

- **Minimal payloads:** never put secrets (OTPs, balances, message bodies) in a notification; fetch details after authenticated open. Set sensitive notifications to hide content on the lock screen / exclude from history.
- **Server-side authorization for every action:** treat the push payload as untrusted; any action it names must be authorized and validated on the server when the app acts — never act on a payload field alone.
- **Token hygiene:** treat the registration token as a routing id — don't log it, don't send it to third parties, rotate on signals; don't use it as an authenticator.
- **Keep provider credentials server-side:** never embed the FCM server key / APNs provider key in the app.
- Validate/allow-list any deep link carried in a payload (see the deep-link page).

---

## 📡 Detection & Logging (defender's view)

Server: log push sends and alert on sends from unexpected principals; detect client actions that correlate with pushes but lack a matching authenticated request. Client: avoid logging tokens; flag handlers that act on payloads without a server round-trip.

---

## 🧩 Platform Notes

- **Android/FCM:** `data` messages invoke handler code (incl. background) — the main action-trust surface; notification visibility is per-channel. *(FACT: confirm current FCM behavior + channel settings.)*
- **iOS/APNs:** content-available/silent pushes wake the app; lock-screen visibility and notification-service extensions govern content handling. Provider auth uses APNs keys/certs — server-side only.

---

## 🧪 Build-a-Lab

A throwaway app registered to your own FCM/APNs project. Demonstrate: a sensitive notification visible on the lock screen; a `data` payload whose field drives a deep link / action with no server check; and (for the report) the risk of an embedded provider key. Then minimize payloads, hide sensitive content, add server-side authorization for actions, and keep the provider key server-side.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/push-fcm-abuse/`](labs/push-fcm-abuse/)** — a push-handler + token-flow evaluator shows a lock-screen secret, a payload field driving an action with no server authorization, and a leaked provider key; fixed = minimal payload + server-side authorization + token hygiene. Dummy `CANARY-7F3A`, non-weaponized.

> Your own throwaway app + your own FCM/APNs project + your own device only. The offline lab models the handler/token decisions; the README gives the real send/observe proof steps.

---

## ✅ Tester's Checklist

```
[ ] Traced the registration-token flow (logs / egress / third parties)
[ ] Checked lock-screen visibility + notification history for sensitive content
[ ] Mapped payload fields → client actions; tested action without server authz
[ ] Checked for embedded FCM server key / APNs provider credential
[ ] Validated any payload-carried deep link
[ ] Graded EVIDENCE; scored CVSS v4.0 and STATED the sending precondition; graded chains
[ ] Mapped to MASVS-PLATFORM / MASVS-PRIVACY and (verified) Mobile Top 10 category
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Likely (class)** — embedded provider keys, lock-screen secret leakage, and payload-driven actions are recurring documented findings; cite the specific writeup in a deliverable.
- **FACT: Verify per target** — FCM/APNs payload semantics, channel/visibility settings, and silent-push behavior are version- and platform-gated; confirm against current docs.
- **FACT: Unverified** — specific MITRE ATT&CK Mobile `Txxxx` ID and exact Mobile Top 10 (2024) M-number not asserted; confirm per engagement.
- **EVIDENCE note** — VERIFIED when a payload drives an action or a secret is read off the lock screen; always state the sending precondition (token + a way to send) in the CVSS rationale.

---

## 📚 References (verify before quoting in client work)

- OWASP MASVS 2.1.0 — MASVS-PLATFORM, MASVS-PRIVACY (mas.owasp.org).
- OWASP MASTG v2.0.0 — notification / messaging test cases (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M8 Security Misconfiguration, M6 Inadequate Privacy Controls, M3 Insecure Authentication/Authorization.
- Firebase — FCM data vs notification messages, server keys / provider auth, token management.
- Apple — APNs provider authentication, silent/background notifications, notification service extensions, lock-screen privacy.
- MITRE ATT&CK for Mobile — delivery/C2 via push / data exposure (map technique ID).
