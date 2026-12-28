#!/usr/bin/env python3
"""
❌ VULNERABLE crypto — LAB ONLY. Pure Python 3 stdlib (hashlib only), no deps.

CRYPTOGRAPHY MISUSE. Two classic mobile mistakes, shown deterministically:
  1) a HARDCODED key compiled into the app (recoverable → all ciphertext decryptable), and
  2) ECB mode — identical plaintext blocks produce identical ciphertext blocks, so structure leaks
     even without the key.

We model a block cipher with a keyed per-block hash (toy, stdlib-only) purely to demonstrate the ECB
pattern-leakage property. This is NOT real AES and NOT a cipher to use — it's a teaching stand-in.

See ../../Cryptography-Misuse.md.  Run:  python3 vulnerable_crypto.py
"""
import hashlib

HARDCODED_KEY = b"CANARY-7F3A-appsigning"   # BUG: key shipped inside the app
BLOCK = 16


def _blocks(data):
    data += b"\x00" * ((-len(data)) % BLOCK)
    return [data[i:i+BLOCK] for i in range(0, len(data), BLOCK)]


def ecb_encrypt(plaintext, key):
    # BUG: ECB — each block enciphered independently with no IV/chaining.
    out = []
    for blk in _blocks(plaintext):
        ks = hashlib.sha256(key + blk).digest()[:BLOCK]  # toy keyed block transform
        out.append(ks)
    return out


if __name__ == "__main__":
    # A message with a repeating structure (e.g. a 16-byte record repeated)
    record = b"ACCOUNT=00001234"   # exactly one block
    msg = record * 3 + b"BALANCE=00000500"
    ct = ecb_encrypt(msg, HARDCODED_KEY)

    print(f"[*] hardcoded key recoverable from app: {HARDCODED_KEY.decode()}")
    print("[*] ECB ciphertext blocks (hex, first 8 bytes each):")
    for i, b in enumerate(ct):
        print(f"    block {i}: {b[:8].hex()}")
    repeats = len(ct) - len(set(ct))
    print(f"\n[=] EVIDENCE: VERIFIED (lab) — {repeats} identical ciphertext block(s): the repeated record")
    print("    leaks through ECB with no key needed, AND the key CANARY-7F3A is shipped in the app.")
