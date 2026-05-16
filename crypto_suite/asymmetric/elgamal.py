"""ElGamal pédagogique sur groupe multiplicatif modulo p."""

from __future__ import annotations

import secrets
from dataclasses import dataclass

import sympy as sp


@dataclass
class ElGamalKeyPair:
    p: int
    g: int
    x: int
    y: int

    @classmethod
    def generate(cls, bits: int = 256) -> "ElGamalKeyPair":
        p = int(sp.randprime(2 ** (bits - 1), 2**bits))
        g = int(sp.primitive_root(p))
        x = secrets.randbelow(p - 3) + 2
        y = pow(g, x, p)
        return cls(p, g, x, y)

    def encrypt_int(self, message: int) -> tuple[int, int]:
        if not 0 < message < self.p:
            raise ValueError("Le message entier doit être dans ]0, p[.")
        k = secrets.randbelow(self.p - 3) + 2
        return pow(self.g, k, self.p), (message * pow(self.y, k, self.p)) % self.p

    def decrypt_int(self, cipher: tuple[int, int]) -> int:
        c1, c2 = cipher
        shared = pow(c1, self.x, self.p)
        return (c2 * pow(shared, -1, self.p)) % self.p

