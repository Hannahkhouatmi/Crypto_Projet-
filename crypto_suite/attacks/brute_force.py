"""Brute force pédagogique pour César et petits espaces de clés."""

from __future__ import annotations

from crypto_suite.classical.caesar import CaesarCipher


def brute_force_caesar(ciphertext: str) -> list[tuple[int, str, float]]:
    return CaesarCipher.brute_force(ciphertext)

