#!/usr/bin/env python3
"""
OPTIONAL real-tool tier — LAB ONLY. Not part of run_all/CI (filename isn't vulnerable_*/fixed_*).

Dynamic counterpart to the offline root/jailbreak lab: attaches Frida to YOUR OWN throwaway app and
loads a hook that forces the client-side root/jailbreak check to return "clean", demonstrating that a
client-only gate is bypassable at runtime (and that the fixed, server-attested build is not).

Skips cleanly (exit 0) when the `frida` module isn't installed or no device/target is configured, so it
never breaks the offline harness. Use ONLY on an app you own, on a device/emulator you control.

Env:
  LAB_PACKAGE   package/bundle id of YOUR throwaway app (e.g. com.example.lab)
  FRIDA_DEVICE  'usb' (default) or a device id

This script only LAUNCHES a non-weaponized hook against your own app; it ships no exploit for third-party
software. See ../../Runtime-Instrumentation-and-Root-Jailbreak-Bypass.md.
"""
import os
import sys

# A minimal, generic hook. It targets a method name YOU set for your throwaway app; it does nothing to
# any other process. Edit TARGET_JS for your app's actual check method.
TARGET_JS = r"""
// Example only — adapt the class/method to YOUR throwaway app.
// Demonstrates forcing a client-side boolean check to 'clean'. Non-weaponized; your app only.
try {
  Java.perform(function () {
    var Checker = Java.use('com.example.lab.security.RootChecker'); // <-- your class
    Checker.isDeviceRooted.implementation = function () {
      console.log('[frida] forcing isDeviceRooted() -> false (lab)');
      return false;
    };
  });
} catch (e) { console.log('[frida] adapt TARGET_JS to your app: ' + e); }
"""


def main():
    try:
        import frida  # noqa: F401
    except Exception:
        print("[skip] frida not installed — the offline lab covers the mechanic; `pip install frida-tools` to enable.")
        return 0

    pkg = os.environ.get("LAB_PACKAGE")
    if not pkg:
        print("[skip] set LAB_PACKAGE to YOUR OWN throwaway app's id (e.g. com.example.lab) to run.")
        return 0

    import frida
    dev_sel = os.environ.get("FRIDA_DEVICE", "usb")
    try:
        device = frida.get_usb_device(timeout=5) if dev_sel == "usb" else frida.get_device(dev_sel)
    except Exception as e:
        print(f"[skip] no Frida device available ({e.__class__.__name__}): {e}")
        return 0

    try:
        pid = device.spawn([pkg])
        session = device.attach(pid)
        script = session.create_script(TARGET_JS)
        script.on("message", lambda m, d: print(f"[frida msg] {m}"))
        script.load()
        device.resume(pid)
        print(f"[*] attached to {pkg}; root-check hook loaded. Exercise the protected flow in the app.")
        print("[=] EVIDENCE: VERIFIED only when YOU observe the client-only gate bypassed. The fixed,")
        print("    server-attested build should still refuse the action — that's the point of the lab.")
    except Exception as e:
        print(f"[skip] could not attach/spawn {pkg} ({e.__class__.__name__}): {e}")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
