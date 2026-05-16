"""ECC/ECDH avec courbes standard."""

from __future__ import annotations

from dataclasses import dataclass

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.kdf.hkdf import HKDF


@dataclass
class ECDHParty:
    private_key: ec.EllipticCurvePrivateKey

    @classmethod
    def generate(cls, curve: ec.EllipticCurve = ec.SECP256R1()) -> "ECDHParty":
        return cls(ec.generate_private_key(curve))

    def public_key(self) -> ec.EllipticCurvePublicKey:
        return self.private_key.public_key()

    def derive_key(self, peer_public_key: ec.EllipticCurvePublicKey, length: int = 32) -> bytes:
        shared = self.private_key.exchange(ec.ECDH(), peer_public_key)
        return HKDF(algorithm=hashes.SHA256(), length=length, salt=None, info=b"crypto-suite-ecdh").derive(shared)

