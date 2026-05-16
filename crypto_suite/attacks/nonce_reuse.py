"""Attaque nonce/key reuse sur flux XOR."""

from crypto_suite.utils.crypto_utils import xor_bytes


def recover_xor_of_plaintexts(cipher_a: bytes, cipher_b: bytes) -> bytes:
    return xor_bytes(cipher_a, cipher_b)


def known_plaintext_recover(ciphertext: bytes, known_plaintext: bytes) -> bytes:
    return xor_bytes(ciphertext, known_plaintext)

