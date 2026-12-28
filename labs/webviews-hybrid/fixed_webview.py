#!/usr/bin/env python3
"""
✅ FIXED WebView — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

Fixes applied:
  - a strict URL ALLOW-LIST (only first-party HTTPS origins load; everything else is refused),
  - no powerful native bridge exposed to web content (removed; if a bridge is truly needed it is
    narrow, origin-checked, and never a filesystem primitive), and
  - JS stays on only for allow-listed first-party content.
Attacker-controlled URLs don't load, and even if script runs, there is no file-read bridge to call.

Run:  python3 fixed_webview.py
See ../../WebViews-and-Hybrid-Apps.md.
"""

ALLOWLIST = ("https://app.example.com/",)   # first-party origins only


class FixedWebView:
    def __init__(self):
        self.js_enabled = True
        self.allowlist = ALLOWLIST
        self.bridge = None                  # no native file bridge exposed to web content

    def _allowed(self, url):
        return any(url.startswith(origin) for origin in self.allowlist)

    def load(self, url):
        if not self._allowed(url):
            return f"<refused: {url} not in allow-list>"
        return f"loaded {url}"

    def run_page_js(self, js_call):
        # Even if a page runs script, there is no exposed native capability to invoke.
        if self.bridge is None:
            return "<no native bridge exposed>"
        return "<no-op>"


if __name__ == "__main__":
    wv = FixedWebView()
    print("[*] attacker URL:", wv.load("https://evil.example/landing?next=inject"))
    print("[*] first-party URL:", wv.load("https://app.example.com/dashboard"))
    print(f"[*] page JS tries the bridge → {wv.run_page_js('AndroidBridge.readFile(...)')}")
    print("\n[=] Untrusted URLs are refused by the allow-list, and no filesystem bridge is exposed to")
    print("    web content → the sandbox file is unreachable from the page. CANARY-7F3A stays private. Closed.")
