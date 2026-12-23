import Foundation

// ❌ VULNERABLE — DO NOT SHIP.
//
// Writes a session token into UserDefaults, which is a plist in the app container
// (Library/Preferences/<bundle-id>.plist) stored in CLEARTEXT. On a jailbroken device, in a
// backup, or a forensic image, it reads straight out. See ../../Insecure-Data-Storage.md.
//
// Lab only — your own throwaway app + test device. Dummy token: CANARY-7F3A.

struct VulnerableStore {
    func save(sessionToken: String) {
        // BUG: sensitive value persisted in cleartext in the plist.
        UserDefaults.standard.set(sessionToken, forKey: "session_token")
    }

    func load() -> String? {
        UserDefaults.standard.string(forKey: "session_token")
    }
}

/*
 Prove it (jailbroken test device, inspecting the app container):
   plutil -p "<AppContainer>/Library/Preferences/com.example.lab.plist" | grep -i canary
   => "session_token" => "CANARY-7F3A"   // recovered at rest
*/
