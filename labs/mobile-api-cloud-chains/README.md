# Lab: Mobile → API → Cloud Chain (pinning-strip + BOLA + unscoped token)

Backs **[Mobile-to-API-to-Cloud-Chains.md](../../Mobile-to-API-to-Cloud-Chains.md)**.
The capstone lab: how three "medium" issues **compose** into a high-impact chain — the thing that
actually matters in mobile engagements. On a rooted device the client pinning is stripped (API becomes
observable/replayable), the API has **BOLA** (object by id, no ownership check), and a returned object
carries an **unscoped cloud token** — so the attacker walks from the phone to another user's cloud data.
The fix breaks the chain **server-side**, where it must be.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no network, no cloud. Dummy data `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_chain.py` | ❌ pinning-strip → BOLA read → unscoped token → victim's cloud objects |
| `fixed_chain.py` | ✅ object-level authorization + short-lived, prefix-scoped cloud tokens |

## Run it (offline stand-in)

```bash
python3 vulnerable_chain.py   # chains from the phone to CANARY-7F3A cloud data
python3 fixed_chain.py        # BOLA read is 403; scoped token lists only the caller's own prefix
```

## Prove it for real (your own app + your own API)

1. Strip pinning on your test device (Frida) and capture the API with Burp/mitmproxy — see
   [`../pinning-bypass/`](../pinning-bypass/) and [`../root-jailbreak-bypass/`](../root-jailbreak-bypass/).
2. Change an object `id` in a request to one you don't own; if the API returns it, that's **BOLA**
   (OWASP API Security — API1 Broken Object Level Authorization; confirm the current list edition/number).
3. Inspect returned objects/tokens for over-scoped cloud credentials; test what a leaked token can reach.

## Grading the chain (this is the point)

- **EVIDENCE:** VERIFIED in the lab for each link and for the composed chain.
- **Grade the CHAIN, not just the links.** Individually these may read as Medium; composed they reach
  another tenant's data — a **High/Critical** outcome. Score with **CVSS v4.0** for the realized chain and
  show the vector reasoning in the finding; don't let per-link severities hide the real impact.
- **FACT:** the OWASP API category number (API1:BOLA) and any ATT&CK technique should be **confirmed**
  against the current OWASP API Top 10 edition and MITRE this session — **Unverified** as written here.
  Cross-surface scoring belongs to you per engagement.
