"""
Vote électronique avec chiffrement homomorphique additif (Paillier, g = n+1).

Exercice 6.4 : E(v1) · E(v2) · … ≡ E(v1 + v2 + …) (mod n²)
"""

from __future__ import annotations

import json
import secrets
from dataclasses import dataclass, field
from math import gcd
from typing import Dict, List, Tuple


def _lcm(a: int, b: int) -> int:
    return a * b // gcd(a, b)


def _modinv(a: int, m: int) -> int:
    return pow(a, -1, m)


@dataclass
class PaillierPublicKey:
    n: int
    n_sq: int


@dataclass
class PaillierPrivateKey:
    public: PaillierPublicKey
    lam: int
    mu: int


class PaillierCrypto:
    """Paillier avec g = n + 1 (variante pédagogique standard)."""

    @staticmethod
    def generate_keypair(bit_length: int = 768) -> Tuple[PaillierPublicKey, PaillierPrivateKey]:
        bit_length = max(bit_length, 512)
        for _ in range(64):
            p = secrets.randbits(bit_length // 2) | (1 << (bit_length // 2 - 1)) | 1
            q = secrets.randbits(bit_length // 2) | (1 << (bit_length // 2 - 1)) | 1
            if p == q:
                continue
            n = p * q
            lam = _lcm(p - 1, q - 1)
            if gcd(lam, n) != 1:
                continue
            n_sq = n * n
            mu = _modinv(lam, n)
            pub = PaillierPublicKey(n=n, n_sq=n_sq)
            return pub, PaillierPrivateKey(public=pub, lam=lam, mu=mu)
        raise RuntimeError("Échec génération clés Paillier")

    @staticmethod
    def _L(u: int, n: int) -> int:
        return (u - 1) // n

    @classmethod
    def encrypt(cls, pub: PaillierPublicKey, message: int) -> int:
        if message < 0 or message >= pub.n:
            raise ValueError(f"Message hors Z_{pub.n}")
        while True:
            r = secrets.randbelow(pub.n - 1) + 1
            if gcd(r, pub.n) == 1:
                break
        return ((1 + pub.n * message) * pow(r, pub.n, pub.n_sq)) % pub.n_sq

    @classmethod
    def decrypt(cls, priv: PaillierPrivateKey, ciphertext: int) -> int:
        pub = priv.public
        u = pow(ciphertext, priv.lam, pub.n_sq)
        return (cls._L(u, pub.n) * priv.mu) % pub.n

    @classmethod
    def add_homomorphic(cls, pub: PaillierPublicKey, c1: int, c2: int) -> int:
        return (c1 * c2) % pub.n_sq


@dataclass
class HomomorphicVoteSystem:
    """Vote anonyme : bulletins chiffrés, décompte homomorphique."""

    priv: PaillierPrivateKey
    pub: PaillierPublicKey
    used_tokens: set = field(default_factory=set)
    encrypted_ballots: List[int] = field(default_factory=list)
    choices: List[str] = field(default_factory=lambda: ["Oui", "Non", "Abstention"])

    @classmethod
    def create(cls, key_bits: int = 768) -> "HomomorphicVoteSystem":
        pub, priv = PaillierCrypto.generate_keypair(key_bits)
        return cls(priv=priv, pub=pub)

    def issue_token(self) -> str:
        token = secrets.token_hex(16)
        while token in self.used_tokens:
            token = secrets.token_hex(16)
        return token

    def cast_encrypted_vote(self, token: str, choice: str) -> Tuple[str, int]:
        if token in self.used_tokens:
            raise ValueError("Token déjà utilisé")
        if choice not in self.choices:
            raise ValueError("Choix invalide")
        value_map = {self.choices[0]: 1, self.choices[1]: 0, self.choices[2]: 0}
        ct = PaillierCrypto.encrypt(self.pub, value_map[choice])
        self.encrypted_ballots.append(ct)
        self.used_tokens.add(token)
        return secrets.token_hex(8), ct

    def homomorphic_tally(self) -> Dict[str, object]:
        if not self.encrypted_ballots:
            return {"total_yes_votes": 0, "ballot_count": 0}
        aggregate = self.encrypted_ballots[0]
        for ct in self.encrypted_ballots[1:]:
            aggregate = PaillierCrypto.add_homomorphic(self.pub, aggregate, ct)
        total = PaillierCrypto.decrypt(self.priv, aggregate)
        return {
            "total_yes_votes": total,
            "ballot_count": len(self.encrypted_ballots),
            "homomorphic_property": "E(v1)·E(v2)·… = E(v1+v2+…)",
        }

    def export_audit(self) -> str:
        return json.dumps(
            {"ballots": len(self.encrypted_ballots), "tally": self.homomorphic_tally()},
            indent=2,
        )

    def qr_registration(self, token: str) -> str:
        return json.dumps({"action": "vote", "token": token})
