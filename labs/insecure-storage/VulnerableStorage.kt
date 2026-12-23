package com.example.lab

import android.content.Context

/**
 * ❌ VULNERABLE — DO NOT SHIP.
 *
 * Writes a session token straight into SharedPreferences. On Android this is an XML file in the
 * app's private sandbox (/data/data/<pkg>/shared_prefs/auth.xml) stored in CLEARTEXT.
 *
 * "Private sandbox" is not encryption-at-rest: a rooted device, an adb backup, a debuggable build
 * (run-as), or a forensic image all read it. See ../../Insecure-Data-Storage.md.
 *
 * Lab only — your own throwaway app + test device. Dummy token: CANARY-7F3A.
 */
class VulnerableStore(context: Context) {

    private val prefs = context.getSharedPreferences("auth", Context.MODE_PRIVATE)

    fun save(sessionToken: String) {
        // BUG: sensitive value persisted in cleartext.
        prefs.edit().putString("session_token", sessionToken).apply()
    }

    fun load(): String? = prefs.getString("session_token", null)
}

/*
 * Prove it:
 *   adb shell "run-as com.example.lab cat /data/data/com.example.lab/shared_prefs/auth.xml"
 *   => <string name="session_token">CANARY-7F3A</string>   // recovered at rest
 */
