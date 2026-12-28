# Lab: WebView JS Bridge → Sandbox Read → Allow-List + No-Bridge Fix

Backs **[WebViews-and-Hybrid-Apps.md](../../WebViews-and-Hybrid-Apps.md)**.
A WebView with JavaScript enabled, a native `addJavascriptInterface` file-read bridge, and no URL
allow-list lets any attacker-influenceable page (open redirect, injected iframe, cleartext MITM,
malicious deep link) call the bridge and read a private file. The fix removes the filesystem bridge and
enforces a first-party HTTPS allow-list.

> ⚠️ Lab only. Pure Python 3 stdlib — no device, no deps. Dummy token `CANARY-7F3A`.

---

## Files

| File | Role |
|---|---|
| `vulnerable_webview.py` | ❌ JS on + native file bridge + no allow-list → page reads the sandbox |
| `fixed_webview.py` | ✅ no native file bridge + strict first-party URL allow-list |

## Run it (offline stand-in)

```bash
python3 vulnerable_webview.py   # attacker page calls AndroidBridge.readFile → CANARY-7F3A
python3 fixed_webview.py        # attacker URL refused; no bridge to call
```

## Prove it for real (your own app + your own test device)

1. In a throwaway app, add a WebView with `setJavaScriptEnabled(true)` and
   `addJavascriptInterface(obj, "AndroidBridge")` where `obj` exposes a file read.
2. Load a page you control that calls `AndroidBridge.readFile('/data/data/.../token.txt')` and posts the
   result out. **EVIDENCE: VERIFIED (lab).**
3. Remove the filesystem bridge, add a `WebViewClient.shouldOverrideUrlLoading` allow-list (first-party
   HTTPS only), disable `setAllowFileAccess*`, and confirm the page can no longer reach native data.

## Grades

- **EVIDENCE:** VERIFIED in the lab (bridge read pre-fix; refused post-fix).
- **FACT:** exact API behavior differs by platform/version — `addJavascriptInterface` is only
  reachable from JS on API 17+ for `@JavascriptInterface`-annotated methods; `setAllowFileAccess`
  defaults changed across API levels; iOS `WKWebView` message handlers differ. Treat these specifics as
  **Unverified** until confirmed against current platform docs for the OS you test. No ATT&CK ID asserted.
