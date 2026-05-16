"""Tests de fumée pour la soutenance."""

from crypto_suite.classical.caesar import CaesarCipher
from crypto_suite.classical.vigenere import VigenereCipher
from crypto_suite.hashing.sha256_hash import sha256_digest
from crypto_suite.symmetric.aes import AESCipher


def test_caesar_roundtrip() -> None:
    cipher = CaesarCipher(7)
    assert cipher.decrypt(cipher.encrypt("Bonjour")) == "Bonjour"


def test_vigenere_roundtrip() -> None:
    cipher = VigenereCipher("crypto")
    assert cipher.decrypt(cipher.encrypt("ATTACKATDAWN")) == "ATTACKATDAWN"


def test_aes_roundtrip() -> None:
    cipher = AESCipher.from_password("secret")
    token = cipher.encrypt_text("message")
    assert cipher.decrypt_text(token) == "message"


def test_sha256() -> None:
    assert sha256_digest(b"abc").startswith("ba7816")

