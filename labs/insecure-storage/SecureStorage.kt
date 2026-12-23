package com.example.lab

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec
import android.util.Base64

/**
 * ✅ FIXED — the AES-GCM key lives in the Android Keystore (hardware-backed where available) and
 * never leaves it. Only CIPHERTEXT (+ the per-message IV) is persisted. Recovering the prefs file
 * now yields an opaque blob, not the token.
 *
 * Note: androidx.security:security-crypto (EncryptedSharedPreferences) was DEPRECATED in Apr 2025
 * (v1.1.0-alpha07). Current guidance is to use the Keystore directly (shown here) or DataStore+Tink.
 *
 * Still the strongest move is to NOT store the token locally at all — fetch a short-lived one per
 * session. This sample shows correct local protection when you must store something.
 */
class SecureStore(context: Context) {

    private val prefs = context.getSharedPreferences("auth_secure", Context.MODE_PRIVATE)
    private val alias = "lab_token_key"

    private fun key(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getEntry(alias, null) as? KeyStore.SecretKeyEntry)?.let { return it.secretKey }
        val gen = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        gen.init(
            KeyGenParameterSpec.Builder(
                alias,
                KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT
            )
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                // .setUnlockedDeviceRequired(true) / .setUserAuthenticationRequired(true) for stronger binding
                .build()
        )
        return gen.generateKey()
    }

    fun save(sessionToken: String) {
        val c = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE, key()) }
        val ct = c.doFinal(sessionToken.toByteArray())
        prefs.edit()
            .putString("iv", Base64.encodeToString(c.iv, Base64.NO_WRAP))
            .putString("ct", Base64.encodeToString(ct, Base64.NO_WRAP))
            .apply()
    }

    fun load(): String? {
        val iv = prefs.getString("iv", null) ?: return null
        val ct = prefs.getString("ct", null) ?: return null
        val c = Cipher.getInstance("AES/GCM/NoPadding").apply {
            init(Cipher.DECRYPT_MODE, key(), GCMParameterSpec(128, Base64.decode(iv, Base64.NO_WRAP)))
        }
        return String(c.doFinal(Base64.decode(ct, Base64.NO_WRAP)))
    }
}

/*
 * Prove the fix:
 *   adb shell "run-as com.example.lab cat /data/data/com.example.lab/shared_prefs/auth_secure.xml"
 *   => only base64 iv + ciphertext; grep for CANARY returns nothing. Finding closed.
 */
