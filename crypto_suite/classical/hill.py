"""Chiffrement de Hill 2x2 / 3x3."""

from __future__ import annotations

import math
import string
from dataclasses import dataclass

import sympy as sp

from crypto_suite.utils.crypto_utils import normalize_alphabet


@dataclass
class HillCipher:
    """Hill cipher sur l'alphabet A-Z avec matrice inversible modulo 26."""

    key_matrix: list[list[int]]

    def __post_init__(self) -> None:
        self.n = len(self.key_matrix)
        if self.n not in (2, 3) or any(len(row) != self.n for row in self.key_matrix):
            raise ValueError("HillCipher supporte uniquement des matrices 2x2 ou 3x3.")
        det = int(sp.Matrix(self.key_matrix).det())
        if math.gcd(det, 26) != 1:
            raise ValueError("La matrice de clé n'est pas inversible modulo 26.")

    @classmethod
    def from_key_text(cls, key: str) -> "HillCipher":
        clean = normalize_alphabet(key)
        if len(clean) not in (4, 9):
            raise ValueError("La clé Hill textuelle doit contenir 4 ou 9 lettres.")
        n = 2 if len(clean) == 4 else 3
        values = [string.ascii_uppercase.index(ch) for ch in clean]
        return cls([values[i : i + n] for i in range(0, len(values), n)])

    def _blocks(self, text: str) -> list[list[int]]:
        clean = normalize_alphabet(text)
        while len(clean) % self.n:
            clean += "X"
        return [
            [string.ascii_uppercase.index(ch) for ch in clean[i : i + self.n]]
            for i in range(0, len(clean), self.n)
        ]

    def _apply(self, text: str, matrix: sp.Matrix) -> str:
        output: list[str] = []
        for block in self._blocks(text):
            vector = sp.Matrix(block)
            encrypted = matrix * vector % 26
            output.extend(string.ascii_uppercase[int(v)] for v in encrypted)
        return "".join(output)

    def encrypt(self, plaintext: str) -> str:
        return self._apply(plaintext, sp.Matrix(self.key_matrix))

    def decrypt(self, ciphertext: str) -> str:
        inverse = sp.Matrix(self.key_matrix).inv_mod(26)
        return self._apply(ciphertext, inverse)

