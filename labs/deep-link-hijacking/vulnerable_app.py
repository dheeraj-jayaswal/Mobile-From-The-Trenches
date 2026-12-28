#!/usr/bin/env python3
"""
❌ VULNERABLE deep-link handling — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

DEEP LINKS / URL-SCHEME HIJACKING. A deterministic stand-in for a mobile link router that:
  (1) uses an UNVERIFIED custom scheme (myapp://) — so a co-installed app claiming the same scheme can
      intercept links, including an OAuth redirect carrying an auth code, and
  (2) TRUSTS a link parameter (?url=) and loads it straight into a WebView (open redirect / bridge pivot).

See ../../Deep-Links-and-URL-Scheme-Hijacking.md.  Run:  python3 vulnerable_app.py
"""
from urllib.parse import urlparse, parse_qs

OAUTH_CODE = "CANARY-7F3A-oauth-code"


def scheme_is_verified(scheme):
    # BUG: custom scheme, no ownership verification (no App Link / Universal Link)
    return False


def resolve_link(url, other_app_claims_scheme=False):
    """Model which app receives the link. An unverified custom scheme can be won by another app."""
    parsed = urlparse(url)
    if parsed.scheme == "myapp" and not scheme_is_verified(parsed.scheme) and other_app_claims_scheme:
        return {"delivered_to": "attacker-app", "params": parse_qs(parsed.query)}
    return {"delivered_to": "target-app", "params": parse_qs(parsed.query)}


def handle_in_target(params):
    # BUG: trusts ?url= and loads it in a WebView with no allow-list
    url = params.get("url", ["<none>"])[0]
    return f"WebView.loadUrl({url})"


if __name__ == "__main__":
    # (1) OAuth redirect to the custom scheme, intercepted by a co-installed app
    redirect = f"myapp://oauth?code={OAUTH_CODE}"
    r = resolve_link(redirect, other_app_claims_scheme=True)
    print(f"[1] OAuth redirect delivered to: {r['delivered_to']}  params={r['params']}")

    # (2) parameter trust → WebView open redirect
    link = "myapp://open?url=https://evil.example/inject"
    r2 = resolve_link(link, other_app_claims_scheme=False)
    print(f"[2] target handles link → {handle_in_target(r2['params'])}")

    print("\n[=] EVIDENCE: VERIFIED (lab) — unverified scheme lets the attacker app steal the OAuth code")
    print("    CANARY-7F3A, and an unvalidated url= param drives the WebView to attacker content.")
