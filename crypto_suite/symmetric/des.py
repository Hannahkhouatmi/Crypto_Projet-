"""DES et Triple DES éducatifs."""

from __future__ import annotations

import base64
import hashlib
import os
from dataclasses import dataclass

from Crypto.Cipher import DES, DES3

from crypto_suite.utils.crypto_utils import pkcs7_pad, pkcs7_unpad


@dataclass
class DESCipher:
    key: bytes
    mode: str = "CBC"

    @classmethod
    def from_password(cls, password: str) -> "DESCipher":
        return cls(hashlib.sha256(password.encode()).digest()[:8])

    def encrypt(self, data: bytes) -> bytes:
        iv = os.urandom(8)
        return iv + DES.new(self.key, DES.MODE_CBC, iv).encrypt(pkcs7_pad(data, 8))

    def decrypt(self, payload: bytes) -> bytes:
        return pkcs7_unpad(DES.new(self.key, DES.MODE_CBC, payload[:8]).decrypt(payload[8:]), 8)

    def encrypt_text(self, text: str) -> str:
        return base64.b64encode(self.encrypt(text.encode())).decode()

    def decrypt_text(self, token: str) -> str:
        return self.decrypt(base64.b64decode(token)).decode(errors="replace")


@dataclass
class TripleDESCipher:
    key: bytes

    @classmethod
    def from_password(cls, password: str) -> "TripleDESCipher":
        raw = hashlib.sha256(password.encode()).digest()[:24]
        return cls(DES3.adjust_key_parity(raw))

    def encrypt(self, data: bytes) -> bytes:
        iv = os.urandom(8)
        return iv + DES3.new(self.key, DES3.MODE_CBC, iv).encrypt(pkcs7_pad(data, 8))

    def decrypt(self, payload: bytes) -> bytes:
        return pkcs7_unpad(DES3.new(self.key, DES3.MODE_CBC, payload[:8]).decrypt(payload[8:]), 8)

    def encrypt_text(self, text: str) -> str:
        return base64.b64encode(self.encrypt(text.encode())).decode()

    def decrypt_text(self, token: str) -> str:
        return self.decrypt(base64.b64decode(token)).decode(errors="replace")

