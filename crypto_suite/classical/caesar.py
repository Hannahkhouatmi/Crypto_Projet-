"""Chiffrement de César et variantes."""

from __future__ import annotations

import string
from typing import Iterable, List, Optional, Tuple

from crypto_suite.utils.crypto_utils import coincidence_index, normalize_alphabet


class CaesarCipher:
    """
    Chiffrement monoalphabétique par décalage (César).

    Supporte l'alphabet latin A-Z et le brute-force automatique.
    """

    ALPHABET = string.ascii_uppercase

    def __init__(self, shift: int = 3) -> None:
        self.shift = shift % 26

    def encrypt(self, plaintext: str, preserve_nonalpha: bool = True) -> str:
        """Chiffre le texte avec le décalage configuré."""
        result: List[str] = []
        for ch in plaintext:
            if ch.isalpha():
                base = ord("A") if ch.isupper() else ord("a")
                offset = (ord(ch) - base + self.shift) % 26
                result.append(chr(base + offset))
            elif preserve_nonalpha:
                result.append(ch)
        return "".join(result)

    def decrypt(self, ciphertext: str, preserve_nonalpha: bool = True) -> str:
        """Déchiffre en inversant le décalage."""
        old = self.shift
        self.shift = (-self.shift) % 26
        try:
            return self.encrypt(ciphertext, preserve_nonalpha)
        finally:
            self.shift = old

    @staticmethod
    def brute_force(ciphertext: str) -> List[Tuple[int, str, float]]:
        """
        Teste les 26 décalages possibles.

        Returns:
            Liste de (shift, texte, indice_coïncidence).
        """
        results: List[Tuple[int, str, float]] = []
        for shift in range(26):
            cipher = CaesarCipher(shift)
            plain = cipher.decrypt(ciphertext)
            ic = coincidence_index(normalize_alphabet(plain))
            results.append((shift, plain, ic))
        return sorted(results, key=lambda x: x[2], reverse=True)

    def encrypt_with_shift(self, text: str, shift: int) -> str:
        """Chiffre avec un décalage temporaire."""
        saved = self.shift
        self.shift = shift % 26
        out = self.encrypt(text)
        self.shift = saved
        return out
