#!/usr/bin/env python3
"""
✅ FIXED deep-link handling — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

Fixes:
  (1) sensitive flows use VERIFIED links only (Android App Links / iOS Universal Links), proven by a
      host-served association file that names this app — a co-installed app cannot win a verified https
      link, and OAuth uses a system auth session (Custom Tabs / ASWebAuthenticationSession) + PKCE, not
      a custom scheme as redirect_uri; and
  (2) link parameters are ALLOW-LISTED — only first-party https URLs may load in the WebView.

Run:  python3 fixed_app.py
See ../../Deep-Links-and-URL-Scheme-Hijacking.md.
"""
from urllib.parse import urlparse, parse_qs

# association file served at https://app.example.com/.well-known/assetlinks.json names THIS app
VERIFIED_HOSTS = {"app.example.com"}
URL_PARAM_ALLOWLIST = ("https://app.example.com/",)


def link_is_verified(url):
    p = urlparse(url)
    return p.scheme == "https" and p.hostname in VERIFIED_HOSTS


def resolve_link(url, other_app_claims_scheme=False):
    # Verified https App/Universal Links cannot be claimed by another app.
    if link_is_verified(url):
        return {"delivered_to": "target-app", "params": parse_qs(urlparse(url).query)}
    # anything else (custom scheme) is NOT used for sensitive flows
    return {"delivered_to": "ignored-for-sensitive-flows", "params": {}}


def handle_in_target(params):
    url = params.get("url", ["<none>"])[0]
    if any(url.startswith(a) for a in URL_PARAM_ALLOWLIST):
        return f"WebView.loadUrl({url})"
    return f"<refused: {url} not first-party>"


if __name__ == "__main__":
    # OAuth no longer rides a custom scheme; the verified https link can't be hijacked
    print(f"[1] verified link delivered to: {resolve_link('https://app.example.com/oauth?code=x')['delivered_to']}")
    print(f"[1] legacy custom scheme for sensitive flow: {resolve_link('myapp://oauth?code=x', other_app_claims_scheme=True)['delivered_to']}")
    # parameter allow-list
    good = resolve_link("https://app.example.com/open?url=https://app.example.com/dashboard")
    bad = resolve_link("https://app.example.com/open?url=https://evil.example/inject")
    print(f"[2] first-party url param → {handle_in_target(good['params'])}")
    print(f"[2] attacker url param    → {handle_in_target(bad['params'])}")
    print("\n[=] Verified links can't be intercepted, OAuth uses a system auth session + PKCE (no scheme")
    print("    redirect), and url= is allow-listed → no code theft, no WebView open-redirect. Closed.")
