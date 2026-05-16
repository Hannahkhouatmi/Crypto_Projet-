"""One-Time Pad et démonstration de réutilisation de clé."""

from __future__ import annotations

import os

from crypto_suite.utils.crypto_utils import xor_bytes


class OneTimePad:
    """OTP byte-à-byte: parfaitement sûr seulement si la clé est aléatoire, unique et aussi longue."""

    @staticmethod
    def generate_key(length: int) -> bytes:
        return os.urandom(length)

    @staticmethod
    def encrypt(plaintext: bytes, key: bytes) -> bytes:
        if len(key) < len(plaintext):
            raise ValueError("La clé OTP doit être au moins aussi longue que le message.")
        return xor_bytes(plaintext, key)

    @staticmethod
    def decrypt(ciphertext: bytes, key: bytes) -> bytes:
        return OneTimePad.encrypt(ciphertext, key)

    @staticmethod
    def nonce_reuse_leak(cipher_a: bytes, cipher_b: bytes) -> bytes:
        """C1 xor C2 = P1 xor P2 si la même clé OTP est réutilisée."""
        return xor_bytes(cipher_a, cipher_b)

