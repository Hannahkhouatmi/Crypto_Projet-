"""Chiffrement de Vigenère et outils d'analyse."""

from __future__ import annotations

import string
from dataclasses import dataclass

from crypto_suite.utils.crypto_utils import coincidence_index, normalize_alphabet


@dataclass
class VigenereCipher:
    """Chiffrement polyalphabétique de Vigenère."""

    key: str
    alphabet: str = string.ascii_uppercase

    def __post_init__(self) -> None:
        normalized = normalize_alphabet(self.key, self.alphabet)
        if not normalized:
            raise ValueError("La clé Vigenère doit contenir au moins une lettre.")
        self.key = normalized

    def _crypt(self, text: str, direction: int) -> str:
        result: list[str] = []
        key_index = 0
        for char in text:
            if char.isalpha():
                base = ord("A") if char.isupper() else ord("a")
                shift = self.alphabet.index(self.key[key_index % len(self.key)])
                result.append(chr(base + ((ord(char) - base + direction * shift) % 26)))
                key_index += 1
            else:
                result.append(char)
        return "".join(result)

    def encrypt(self, plaintext: str) -> str:
        return self._crypt(plaintext, 1)

    def decrypt(self, ciphertext: str) -> str:
        return self._crypt(ciphertext, -1)

    @staticmethod
    def estimate_key_length(ciphertext: str, max_len: int = 16) -> list[tuple[int, float]]:
        """Classe les longueurs probables par indice de coïncidence moyen."""
        text = normalize_alphabet(ciphertext)
        scores: list[tuple[int, float]] = []
        for length in range(1, max_len + 1):
            columns = [text[i::length] for i in range(length)]
            score = sum(coincidence_index(col) for col in columns) / length
            scores.append((length, score))
        return sorted(scores, key=lambda item: item[1], reverse=True)

