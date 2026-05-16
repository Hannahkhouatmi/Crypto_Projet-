"""RC4 pour compatibilité et démonstration d'algorithme déprécié."""

from __future__ import annotations

import base64
from dataclasses import dataclass

from Crypto.Cipher import ARC4


@dataclass
class RC4Cipher:
    key: bytes

    def encrypt(self, data: bytes) -> bytes:
        return ARC4.new(self.key).encrypt(data)

    def decrypt(self, data: bytes) -> bytes:
        return ARC4.new(self.key).decrypt(data)

    def encrypt_to_base64(self, data: bytes) -> str:
        return base64.b64encode(self.encrypt(data)).decode()

    def decrypt_from_base64(self, token: str) -> bytes:
        return self.decrypt(base64.b64decode(token))

