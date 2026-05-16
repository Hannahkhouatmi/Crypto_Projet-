"""Exemples de tests unitaires pour Crypto Suite."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))


class TestClassical:
    def test_caesar_roundtrip(self):
        from crypto_suite.classical.caesar import CaesarCipher

        c = CaesarCipher(7)
        assert c.decrypt(c.encrypt("HELLO WORLD")) == "HELLO WORLD"

    def test_vigenere_roundtrip(self):
        from crypto_suite.classical.vigenere import VigenereCipher

        v = VigenereCipher("KEY")
        ct = v.encrypt("ATTACKATDAWN")
        assert v.decrypt(ct) == "ATTACKATDAWN"

    def test_otp_roundtrip(self):
        from crypto_suite.classical.otp import OneTimePad

        msg = b"secret"
        key = OneTimePad.generate_key(len(msg))
        ct = OneTimePad.encrypt(msg, key)
        assert OneTimePad.decrypt(ct, key) == msg


class TestSymmetric:
    def test_aes_cbc(self):
        from crypto_suite.symmetric.aes import AESCipher

        aes = AESCipher(os.urandom(32), "CBC")
        pt = b"test message 16b!!"
        payload = aes.encrypt(pt)
        assert aes.decrypt(payload) == pt


class TestHashing:
    def test_sha256_digest(self):
        from crypto_suite.hashing.sha256_hash import sha256_digest

        data = b"test"
        h = sha256_digest(data)
        assert len(h) == 64


class TestAsymmetric:
    def test_rsa_hybrid(self):
        from crypto_suite.asymmetric.rsa import RSAHybridCipher

        rsa = RSAHybridCipher.generate(2048)
        token = rsa.encrypt(b"hello")
        assert rsa.decrypt(token) == b"hello"


class TestAttacks:
    def test_mitm_dh(self):
        from crypto_suite.attacks.mitm_attack import simulate_dh_mitm

        r = simulate_dh_mitm()
        assert r.alice_bob_key_equal is False
        assert r.alice_attacker_key_equal is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
