"""Signatures DSA."""

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import dsa


class DSASignature:
    def __init__(self) -> None:
        self.private_key = dsa.generate_private_key(key_size=2048)

    def sign(self, data: bytes) -> bytes:
        return self.private_key.sign(data, hashes.SHA256())

    def verify(self, data: bytes, signature: bytes) -> bool:
        try:
            self.private_key.public_key().verify(signature, data, hashes.SHA256())
            return True
        except InvalidSignature:
            return False

