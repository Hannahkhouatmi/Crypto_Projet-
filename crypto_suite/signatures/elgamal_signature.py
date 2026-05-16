"""Signature ElGamal pédagogique."""

from __future__ import annotations

import hashlib
import math
import secrets
from dataclasses import dataclass

from crypto_suite.asymmetric.elgamal import ElGamalKeyPair


@dataclass
class ElGamalSignature:
    keypair: ElGamalKeyPair

    @classmethod
    def generate(cls) -> "ElGamalSignature":
        return cls(ElGamalKeyPair.generate())

    def _hash(self, data: bytes) -> int:
        return int.from_bytes(hashlib.sha256(data).digest(), "big") % (self.keypair.p - 1)

    def sign(self, data: bytes) -> tuple[int, int]:
        p, g, x = self.keypair.p, self.keypair.g, self.keypair.x
        h = self._hash(data)
        while True:
            k = secrets.randbelow(p - 3) + 2
            if math.gcd(k, p - 1) == 1:
                break
        r = pow(g, k, p)
        s = ((h - x * r) * pow(k, -1, p - 1)) % (p - 1)
        return r, s

    def verify(self, data: bytes, signature: tuple[int, int]) -> bool:
        p, g, y = self.keypair.p, self.keypair.g, self.keypair.y
        r, s = signature
        if not 0 < r < p:
            return False
        return pow(g, self._hash(data), p) == (pow(y, r, p) * pow(r, s, p)) % p

