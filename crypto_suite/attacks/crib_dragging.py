"""Crib dragging pour deux chiffrements XOR réutilisant le même flux."""

from __future__ import annotations

from crypto_suite.utils.crypto_utils import xor_bytes


def crib_drag(cipher_xor: bytes, crib: str) -> list[tuple[int, str]]:
    crib_bytes = crib.encode()
    guesses: list[tuple[int, str]] = []
    for offset in range(0, len(cipher_xor) - len(crib_bytes) + 1):
        candidate = xor_bytes(cipher_xor[offset : offset + len(crib_bytes)], crib_bytes)
        if all(32 <= b <= 126 for b in candidate):
            guesses.append((offset, candidate.decode(errors="replace")))
    return guesses

