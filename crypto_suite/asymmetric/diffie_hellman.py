"""Diffie-Hellman classique avec dérivation de clé."""

from __future__ import annotations

from dataclasses import dataclass

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives.kdf.hkdf import HKDF


@dataclass
class DiffieHellmanParty:
    parameters: dh.DHParameters
    private_key: dh.DHPrivateKey

    @classmethod
    def create(cls, key_size: int = 2048) -> "DiffieHellmanParty":
        parameters = dh.generate_parameters(generator=2, key_size=key_size)
        return cls(parameters, parameters.generate_private_key())

    @classmethod
    def from_parameters(cls, parameters: dh.DHParameters) -> "DiffieHellmanParty":
        return cls(parameters, parameters.generate_private_key())

    def public_key(self) -> dh.DHPublicKey:
        return self.private_key.public_key()

    def derive_key(self, peer_public_key: dh.DHPublicKey, length: int = 32) -> bytes:
        shared = self.private_key.exchange(peer_public_key)
        return HKDF(algorithm=hashes.SHA256(), length=length, salt=None, info=b"crypto-suite-dh").derive(shared)

