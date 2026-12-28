# Mobile → API → Cloud Chains — Mobile Red-Team Field Notes

> **Author:** Dheeraj Kumar Jayaswal — Offensive Security Consultant | Web/API, Mobile, Cloud, AI/LLM & Agentic Security
>
> **Surface:** The whole path from the app to the backend to the cloud it runs on · **MASVS:** cross-cutting (AUTH / NETWORK / PLATFORM) + **OWASP API Security Top 10 2023** + cloud frameworks · **Mobile Top 10 (2024):** M3 Insecure Authentication/Authorization, M5 Insecure Communication (as entry points) *(FACT: Verify category mapping on the OWASP MAS/API sites per engagement)* · **MITRE ATT&CK:** chained Initial Access → Credential Access → Lateral Movement → Impact *(techniques by name; confirm `Txxxx` IDs per engagement — FACT: Unverified for specific IDs)*
>
> **Severity:** High → Critical — the point of chaining is that individually-medium mobile findings combine into **backend and cloud compromise**. The mobile app is usually just the *first hop*; the real prize is the API and the cloud behind it.
>
> **Real-world impact:** A mobile app is a client for a backend API that runs in the cloud. The highest-impact engagements don't stop at the device — they walk **app → API → cloud**: a lifted token or a bypassed pinning opens the API; a broken object-level check (BOLA) exposes every user's data; an embedded key or an SSRF-able backend reaches cloud credentials. This is the connective page: it ties the mobile surfaces to my **API-From-The-Trenches** and **Cloud-From-The-Trenches** work and tells the story end-to-end.

---

## 🧭 How To Read This Page

**Fundamentals → The Canonical Chains → Phase 1 (find edges) → Phase 2 (prove safely) → Phase 3 (impact & narrative) → Real-World → Tooling → CVSS v4.0 (reasoned) → Remediation → Detection → Build-a-Lab → Checklist → FACT summary → References.** Each hop links to the page (here or in the API/Cloud repos) that covers it in depth.

---

## 🟢 Start Here — Fundamentals

**The one idea:** the device is the **least interesting** thing you can compromise. The app exists to drive a backend API, and that API runs on cloud infrastructure holding every user's data. So the mobile findings matter mostly as **entry points** to the server side. The tester's value is connecting them: use the app to get into the API, use the API to reach the cloud, and tell that chain as one story — because that's the actual business risk.

**Why mobile testers must think server-side:** almost every durable mobile fix is "enforce it on the server." BOLA/BFLA, token handling, and cloud exposure are *backend* problems reached *through* the mobile client. If you stop at "token stored in cleartext," you've found hop 1; the finding is "…and that token gives full account access via an API with no object-level authorization, whose instance role can read the whole S3 bucket."

**Glossary:**

```
Edge               A trust boundary between surfaces an attacker traverses (app→API, API→cloud).
BOLA / BFLA        Broken Object/Function Level Authorization — the top API risks; reached via the app.
Pivot              Using access at one hop to reach the next.
Blast radius       What the final node + its identity can reach (user data → whole tenant).
Weakest executed link  A chain is only as proven as its least-demonstrated hop.
```

**The map:**

```
   APP ──(lifted token / pinning bypass / embedded key)──► API ──(BOLA/BFLA/mass-assign)──► DATA
    │                                                        │
    │                                                        └──(SSRF / instance role / embedded
    │                                                            cloud key)──► CLOUD ──► TENANT
    │
   DEEP LINK / WEBVIEW ──(injected param)──► API (IDOR/SSRF-shaped)

   The edges are the findings; the app is just where the chain starts.
```

---

## 📖 The Canonical Chains (the catalogue)

```
Chain 1 — Stored token → API → account takeover
  Cleartext/weakly-protected token (→ storage page) → replay against API → full account; if the
  API lacks object-level authz, pivot to OTHER users (BOLA).

Chain 2 — Pinning bypass → full API assessment → BOLA/BFLA
  Bypass pinning (→ comms page) to see the API → test object/function authz with two own accounts →
  cross-user/cross-privilege access (→ API repo).

Chain 3 — Embedded cloud key → cloud
  Key recovered from the binary (→ secrets/reversing pages) → authenticate to cloud directly
  (→ Cloud repo: Secrets-In-Cloud / IAM) → tenant data.

Chain 4 — Deep link / WebView → API injection
  Deep-link/WebView-supplied parameter (→ IPC / WebViews pages) reaches a backend call → IDOR/SSRF-
  shaped bug on the server.

Chain 5 — Client-trusted authz → server honours it → privilege escalation
  App decides isPremium/isAdmin (→ auth page); the API trusts the client claim → real escalation
  (→ API repo: BFLA).

Chain 6 — API SSRF → cloud metadata → role
  A backend endpoint reachable via the app is SSRF-able → cloud metadata → instance role creds
  (→ Cloud repo: Cloud-Metadata-and-SSRF) → account.

Chain 7 — Mobile AI feature → prompt injection → backend/tool
  An on-device/LLM-backed feature takes attacker content → injection → backend tool/API call
  (→ AI-LLM repo) → server-side impact.
```

---

## 🔍 Phase 1 — Find The Edges

```
1. Inventory the path: the app, every API host it talks to, the backend's cloud provider (infer
   from endpoints/headers/keys), and any AI/LLM feature.
2. Get INTO the API: bypass pinning (→ comms page), lift/replay a token (→ storage/auth pages), or
   use an embedded key (→ secrets page). Now you can test the backend as the app does.
3. Test the API properly (this is where impact lives):
     • BOLA — swap object IDs across two own accounts; can A read/modify B's objects?
     • BFLA — call admin/privileged functions as a low-priv account.
     • Mass assignment, injection, SSRF, excessive data exposure (→ API repo).
4. Reach the cloud: embedded cloud keys (→ secrets page), SSRF→metadata (→ Cloud repo), or secrets
   the API leaks.
5. Draw the graph; find the shortest path from an external/app foothold to tenant-level impact.
```

---

## 🧪 Phase 2 — Proving It Safely

```
• Prove each HOP with its page's safe method: canary/test-token for storage & auth; TWO OWN
  ACCOUNTS for BOLA/BFLA (never another user's data); benign read-only identity call for an
  embedded cloud key; benign SSRF canary for metadata.
• Demonstrate the chain to ESTABLISHED IMPACT and STOP — reaching the credential / the admin-
  capable identity / one cross-user object (your second test account) proves the path; you don't
  exfiltrate the whole dataset or seize the tenant to make the point.
• Grade the chain by its WEAKEST EXECUTED link: if hop 3 (cloud) is analysis-only, the end-to-end
  chain is STRONG SIGNAL, not VERIFIED — say exactly where you stopped and what the next hop would
  yield.
```

> The chain's power is also its danger — each hop compounds impact and some cloud actions are destructive/costly. Prove reachability hop-by-hop with benign methods, use **two accounts you own** for cross-user proof, stop at demonstrated control, and document the stopping point.

---

## 💥 Phase 3 — Impact & Narrative

```
The deliverable is the STORY + the graph:
  • Entry (external, via the app) → each edge → final impact (user data → tenant).
  • For each hop: the boundary that failed, the proof, and the control that breaks the chain there.
  • Business impact at the end node (data classes, number of users, blast radius, reversibility).
  • "Cheapest fix with biggest effect": usually ONE server-side control (object-level authz, a
    scoped role, moving a secret off the client) collapses the whole chain — call it out.
```

---

## 🌍 Real-World Incidents

```
BOLA as the dominant API/mobile-backend risk
  Broken object-level authorization reached through mobile/web clients is the #1 API risk class.
  FACT: Likely as a class — cite the specific report/CVE you use.

SSRF → cloud metadata → role (the cross-surface shape)
  The Capital One (2019) pattern — SSRF to IMDS to instance role to data — is the canonical
  app→cloud chain. FACT: Verified (widely documented; drove IMDSv2 + hop-limit) — see Cloud repo.

Embedded cloud keys in apps → direct cloud access
  Live cloud keys recovered from mobile apps reaching backend storage are documented at scale.
  FACT: Likely as a class — cite the specific study.
```

> Chains are told through specific incidents; cite the primary analysis for each. Don't invent CVEs — the lesson is the *path*.

---

## 🧰 Tooling & Automation

```
• App→API — pinning bypass (objection/Frida), Burp/mitmproxy to capture + manipulate the API.
• API testing — Burp + Autorize-style authz testing with two accounts; GraphQL/REST tooling
  (→ API repo).
• API→cloud — CloudFox/pmapper/ScoutSuite/Prowler once you hold a cloud credential (→ Cloud repo);
  SSRF canaries for metadata.
• Graphing — keep an engagement graph (even drawn) of nodes, identities, and edges — the chain is
  the deliverable. No single tool spans all surfaces; the synthesis is manual and is the value.
```

> Version-aware: record tool versions. The cross-surface synthesis (connecting mobile, API, and cloud outputs into one path) is manual and is where the tester earns their keep.

---

## 📊 CVSS v4.0 — Example Assessment (reasoned, not official)

Representative **Chain 1→2** (cleartext token on a stolen/rooted device → API replay → BOLA → other users' data):

```
Vector: CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:H/VA:N/SC:H/SI:H/SA:N

Reasoning:
  AV:N        the decisive impact (API/BOLA) is remote; model the initial token-lift's AV on its
              own page (often AV:P) and score the CHAIN at its demonstrated end impact.
  AC:L / AT:N straightforward once the token is held and the API lacks object-level authz.
  PR:L        a valid (own) account / a lifted token is the precondition.
  UI:N        no victim interaction for the API abuse.
  VC:H / VI:H BOLA → read + modify OTHER users' data at scale.
  SC:H / SI:H subsequent systems = the backend dataset (and cloud, if the chain extends).
```

> EVIDENCE: reasoned, not official. **Score the chain at its demonstrated impact, but caveat the weakest executed link.** If the cloud hop is analysis-only, say the end-to-end chain is STRONG SIGNAL. Breaking any single edge (object-level authz, token binding, scoped role) drops the realised severity — make that the headline remediation.

---

## 🛡️ Remediation

```
1. Enforce authorization on the SERVER, per object and per function. Object-level checks kill BOLA;
   function-level checks kill BFLA — the single highest-leverage fix for mobile-backed APIs.
2. Harden tokens. Short-lived, revocable, device/app-bound tokens stored in Keystore/Keychain
   (→ storage/auth pages) so a lifted token is low-value and short-lived.
3. Keep secrets off the client. No backend/cloud keys in the app (→ secrets page); per-session
   tokens from the backend.
4. Scope cloud identities. Least-privilege instance/function roles; enforce IMDSv2 + block metadata
   egress so an SSRF-able backend can't mint cloud creds (→ Cloud repo).
5. Validate server-side everything the client sends. Never trust client-decided authz/price/
   entitlement; validate deep-link/WebView-supplied params server-side.
6. Fix the edge, not just the node. Prioritise the one server-side control that collapses the most
   chains.
```

---

## 📡 Detection & Logging (defender's view)

```
• Correlate ACROSS surfaces: app anomalies (new device/pinning-failure) + API authz failures /
  cross-object access + cloud role-cred use from unexpected sources = a chain in progress.
• Backend: alert on BOLA-shaped access (one principal touching many objects), token replay, admin-
  function calls from non-admins, and SSRF-shaped outbound to metadata (→ Cloud repo).
• Build detections for the EDGES (app→API, API→cloud), not only per-surface events.
```

---

## 🧪 Build-a-Lab

```
• Stand up a small backend API with object IDs + two test accounts behind a mobile app; bypass
  pinning, lift a token, and walk Chain 1→2 (token → API → BOLA) with your two accounts; then add
  object-level authz and show the chain break.
• Add a cloud leg: give the backend an over-broad instance role + an SSRF-able endpoint; walk
  SSRF→metadata→role (→ Cloud repo) and fix one edge (IMDSv2 / role scope).
• CloudGoat / crAPI-style targets for the API→cloud legs. FACT: confirm current targets.
```

Your own apps/accounts/cloud; two own accounts for cross-user proof; stop at demonstrated control; benign methods per hop.

---

## 🧑‍💻 Hands-On — Dummy Lab (vulnerable → prove → fixed)

> ▶ **Runnable offline lab (pure-Python stand-in, no device/deps):** **[`labs/mobile-api-cloud-chains/`](labs/mobile-api-cloud-chains/)** — pinning-strip + BOLA + an unscoped cloud token chain from the phone to another user's cloud data → break it server-side (object-level authz + scoped tokens). Dummy `CANARY-7F3A`, non-weaponized.

> **Two accounts you own.** The device is hop 1; the finding lives in the API. Prove cross-user access with your own second account — never real users' data.

**❌ Vulnerable (backend the app drives)** — object returned by ID with no ownership check (BOLA):

```python
@app.get("/api/orders/<oid>")
def order(oid):
    return db.orders[oid]          # BUG: no check that the caller OWNS order oid
```

**🎯 Prove it** — bypass pinning to see the API, then swap your own account A's token onto account B's object ID:

```bash
objection -g com.example.lab explore   # android sslpinning disable → read the API in Burp
# account A's token, account B's order id:
curl -H "Authorization: Bearer <A_TOKEN>" https://api.example.com/api/orders/<B_ORDER_ID>
# => B's order returned to A. EVIDENCE: VERIFIED BOLA through the app (two OWN accounts, redact).
# extend: embedded cloud key (secrets lab) or SSRF→metadata (see Cloud repo) → cloud hop.
```

**✅ Fixed** — enforce object-level authorization server-side (the single edge that collapses the chain):

```python
@app.get("/api/orders/<oid>")
def order(oid):
    o = db.orders.get(oid)
    if not o or o.owner_id != current_user.id: abort(404)   # ownership check
    return o
# + short-lived device-bound tokens, least-priv instance role, IMDSv2 — break any one edge, break the chain.
```

> Grade the chain by its weakest *executed* link; reaching one cross-user object (your 2nd account) proves the path — don't exfiltrate the dataset.

---

## ✅ Tester's Checklist

```
[ ] Inventoried the path: app → API host(s) → cloud provider → any AI feature
[ ] Got into the API (pinning bypass / token replay / embedded key) using the relevant pages' methods
[ ] Tested BOLA/BFLA/mass-assignment/SSRF with TWO own accounts (→ API work)
[ ] Reached cloud where present (embedded key / SSRF→metadata) — benign, read-only (→ Cloud work)
[ ] Drew the attack graph; identified the shortest app→tenant path
[ ] Proved each hop with its safe method; stopped at demonstrated control; documented the stopping point
[ ] Graded the chain by its weakest EXECUTED link (not best case)
[ ] Identified the single server-side edge whose fix collapses the most chains
[ ] Scored CVSS v4.0 at demonstrated chain impact, with the weakest-link caveat
[ ] Cross-referenced the API-From-The-Trenches and Cloud-From-The-Trenches pages for each hop
```

---

## 🔎 Remaining Uncertainty / FACT Summary

- **FACT: Verified** — Capital One (2019) SSRF→IMDS→role→data as the canonical cross-surface chain (see Cloud repo).
- **FACT: Likely (class)** — BOLA as the dominant API risk reached via mobile clients, and embedded cloud keys reaching backends, as documented classes; cite the specific report in a deliverable.
- **FACT: Unverified** — specific MITRE ATT&CK `Txxxx` IDs and exact Mobile/API Top 10 numbering not asserted; confirm per engagement.
- **EVIDENCE note** — grade a chain by its weakest *executed* link; reaching one cross-user object (your second test account) / the admin-capable identity is sufficient proof — don't take full impact. CVSS is scored at demonstrated impact with an explicit caveat.

---

## 📚 References (verify before quoting in client work)

- OWASP API Security Top 10 (2023) — BOLA/BFLA (confirm current edition) — see **API-From-The-Trenches**.
- OWASP MASVS 2.1.0 — MASVS-AUTH/NETWORK/PLATFORM (mas.owasp.org).
- OWASP Mobile Top 10 (2024) — M3, M5 as entry points.
- MITRE ATT&CK — chained tactics (Initial Access → Credential Access → Lateral Movement → Impact).
- Capital One (2019) analyses (SSRF→IMDS→role).
- Related repos: **API-From-The-Trenches** (API hop) · **Cloud-From-The-Trenches** (Cloud-Metadata-and-SSRF, Secrets-In-Cloud, IAM, Cross-Surface-Chains) · **AI-LLM-From-The-Trenches** (AI feature hop).
