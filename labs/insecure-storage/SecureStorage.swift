import Foundation
import Security

// ✅ FIXED — stores the token in the iOS Keychain with a strict accessibility class
// (kSecAttrAccessibleWhenUnlockedThisDeviceOnly): readable only while the device is unlocked, and
// excluded from iCloud/iTunes backups. It no longer appears in the app's plist.
//
// For a stronger binding, add a SecAccessControl with .biometryCurrentSet so the item requires a
// biometric to read (see ../../Authentication-Authorization-and-Biometrics.md).
//
// As always: not storing the token locally at all (short-lived server-issued tokens) beats any
// local storage. This shows correct local protection when you must store something.

struct SecureStore {
    private let account = "session_token"
    private let service = "com.example.lab.auth"

    func save(sessionToken: String) {
        let data = Data(sessionToken.utf8)
        // Remove any existing item first (idempotent).
        SecItemDelete([
            kSecClass: kSecClassGenericPassword,
            kSecAttrService: service,
            kSecAttrAccount: account
        ] as CFDictionary)

        let attrs: [CFString: Any] = [
            kSecClass: kSecClassGenericPassword,
            kSecAttrService: service,
            kSecAttrAccount: account,
            kSecValueData: data,
            kSecAttrAccessible: kSecAttrAccessibleWhenUnlockedThisDeviceOnly
        ]
        SecItemAdd(attrs as CFDictionary, nil)
    }

    func load() -> String? {
        let query: [CFString: Any] = [
            kSecClass: kSecClassGenericPassword,
            kSecAttrService: service,
            kSecAttrAccount: account,
            kSecReturnData: true,
            kSecMatchLimit: kSecMatchLimitOne
        ]
        var out: AnyObject?
        guard SecItemCopyMatching(query as CFDictionary, &out) == errSecSuccess,
              let data = out as? Data else { return nil }
        return String(decoding: data, as: UTF8.self)
    }
}

/*
 Prove the fix:
   plutil -p "<AppContainer>/Library/Preferences/com.example.lab.plist" | grep -i canary
   => nothing. The token is a Keychain item with a strict accessibility class. Finding closed.
*/
