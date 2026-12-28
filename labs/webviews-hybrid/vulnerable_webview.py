#!/usr/bin/env python3
"""
❌ VULNERABLE WebView bridge — LAB ONLY. Pure Python 3 stdlib, no device, no deps.

WEBVIEWS / HYBRID APPS. A deterministic stand-in for an Android WebView that:
  - enables JavaScript,
  - exposes a native bridge (addJavascriptInterface) with a file-read method, and
  - loads attacker-influenceable content with no URL allow-list.
Any page the WebView ends up loading (open redirect, injected iframe, MITM'd http, malicious deep link)
can call the bridge and read a private file.

See ../../WebViews-and-Hybrid-Apps.md.  Run:  python3 vulnerable_webview.py
"""

PRIVATE_FILE = {"/data/data/com.example.lab/files/token.txt": "CANARY-7F3A-session"}


class NativeBridge:
    # BUG: a powerful native capability exposed straight to JS with no origin checks
    def readFile(self, path):
        return PRIVATE_FILE.get(path, f"<no file at {path}>")


class VulnerableWebView:
    def __init__(self):
        self.js_enabled = True             # BUG (in this context): JS on + bridge + untrusted content
        self.allowlist = None              # BUG: no URL allow-list
        self.bridge = NativeBridge()       # exposed as window.AndroidBridge

    def load(self, url):
        # No allow-list check — any URL is loaded and can reach the bridge.
        return f"loaded {url}"

    def run_page_js(self, js_call):
        # Models the loaded page invoking the exposed bridge.
        if js_call == "AndroidBridge.readFile('/data/data/com.example.lab/files/token.txt')":
            return self.bridge.readFile("/data/data/com.example.lab/files/token.txt")
        return "<no-op>"


if __name__ == "__main__":
    wv = VulnerableWebView()
    print("[*]", wv.load("https://evil.example/landing?next=inject"))     # attacker-controlled content
    leaked = wv.run_page_js("AndroidBridge.readFile('/data/data/com.example.lab/files/token.txt')")
    print(f"[*] page JS called the native bridge → {leaked}")
    print("\n[=] EVIDENCE: VERIFIED (lab) — JS enabled + native file bridge + no URL allow-list lets")
    print("    attacker-controlled page content read the sandbox file and exfiltrate CANARY-7F3A.")
