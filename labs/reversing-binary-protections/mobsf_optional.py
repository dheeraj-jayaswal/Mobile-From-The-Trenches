#!/usr/bin/env python3
"""
OPTIONAL real-tool tier — LAB ONLY. Not part of run_all/CI (filename isn't vulnerable_*/fixed_*).

Runs the reversing lab's "recover a client-side secret" step against a REAL static-analysis backend
(OWASP MobSF) instead of the offline string fixture, when one is available. It:
  - uploads an APK you own to a MobSF server, triggers a scan, and reports whether the planted canary /
    hardcoded secrets were found.

Skips cleanly (exit 0) when `requests` isn't installed or MobSF env vars aren't set, so it never breaks
the offline harness. Use ONLY against an app you own, pointed at YOUR OWN MobSF instance.

Env:
  MOBSF_URL      e.g. http://localhost:8000
  MOBSF_API_KEY  your MobSF REST API key
  LAB_APK        path to an APK you own to scan

See ../../Reverse-Engineering-and-Binary-Protections.md.
"""
import os
import sys


def main():
    try:
        import requests  # noqa: F401
    except Exception:
        print("[skip] requests not installed — offline lab covers this; `pip install requests` to enable.")
        return 0

    url = os.environ.get("MOBSF_URL")
    api_key = os.environ.get("MOBSF_API_KEY")
    apk = os.environ.get("LAB_APK")
    if not (url and api_key and apk):
        print("[skip] set MOBSF_URL, MOBSF_API_KEY and LAB_APK (an APK you own) to run the real scan.")
        return 0
    if not os.path.isfile(apk):
        print(f"[skip] LAB_APK not found: {apk}")
        return 0

    import requests
    try:
        with open(apk, "rb") as fh:
            up = requests.post(f"{url}/api/v1/upload",
                               files={"file": (os.path.basename(apk), fh, "application/vnd.android.package-archive")},
                               headers={"Authorization": api_key}, timeout=120)
        up.raise_for_status()
        h = up.json().get("hash")
        requests.post(f"{url}/api/v1/scan", data={"hash": h},
                      headers={"Authorization": api_key}, timeout=600).raise_for_status()
        rep = requests.post(f"{url}/api/v1/report_json", data={"hash": h},
                            headers={"Authorization": api_key}, timeout=120)
        rep.raise_for_status()
        data = rep.json()
        secrets = data.get("secrets") or data.get("possible_secrets") or []
        print(f"[*] MobSF scanned {os.path.basename(apk)} (hash {h})")
        print(f"[*] possible secrets reported: {len(secrets)}")
        for s in secrets[:20]:
            print(f"    - {s}")
        print("[=] EVIDENCE depends on YOUR confirmation of each hit (triage false positives). FACT: scan")
        print("    output must be verified against the actual artifact — don't take the count as ground truth.")
    except Exception as e:
        print(f"[skip] MobSF call failed ({e.__class__.__name__}): {e}")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
