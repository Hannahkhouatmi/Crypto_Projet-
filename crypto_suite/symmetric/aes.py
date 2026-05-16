"""AES moderne avec modes ECB, CBC et CTR."""

from __future__ import annotations

import base64
import hashlib
import os
from dataclasses import dataclass
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Util import Counter

from crypto_suite.utils.crypto_utils import avalanche_ratio, pkcs7_pad, pkcs7_unpad


@dataclass
class AESCipher:
    """Wrapper AES pour texte et fichiers."""

    key: bytes
    mode: str = "CBC"

    def __post_init__(self) -> None:
        if len(self.key) not in (16, 24, 32):
            raise ValueError("AES exige une clé de 16, 24 ou 32 octets.")
        self.mode = self.mode.upper()
        if self.mode not in {"ECB", "CBC", "CTR"}:
            raise ValueError("Mode AES supporté: ECB, CBC, CTR.")

    @classmethod
    def from_password(cls, password: str, bits: int = 256, mode: str = "CBC") -> "AESCipher":
        key = hashlib.sha256(password.encode()).digest()[: bits // 8]
        return cls(key, mode)

    def encrypt(self, data: bytes) -> bytes:
        if self.mode == "ECB":
            return AES.new(self.key, AES.MODE_ECB).encrypt(pkcs7_pad(data, AES.block_size))
        if self.mode == "CBC":
            iv = os.urandom(AES.block_size)
            return iv + AES.new(self.key, AES.MODE_CBC, iv).encrypt(pkcs7_pad(data, AES.block_size))
        nonce = os.urandom(8)
        ctr = Counter.new(64, prefix=nonce)
        return nonce + AES.new(self.key, AES.MODE_CTR, counter=ctr).encrypt(data)

    def decrypt(self, payload: bytes) -> bytes:
        if self.mode == "ECB":
            return pkcs7_unpad(AES.new(self.key, AES.MODE_ECB).decrypt(payload), AES.block_size)
        if self.mode == "CBC":
            iv, ciphertext = payload[: AES.block_size], payload[AES.block_size :]
            return pkcs7_unpad(AES.new(self.key, AES.MODE_CBC, iv).decrypt(ciphertext), AES.block_size)
        nonce, ciphertext = payload[:8], payload[8:]
        ctr = Counter.new(64, prefix=nonce)
        return AES.new(self.key, AES.MODE_CTR, counter=ctr).decrypt(ciphertext)

    def encrypt_text(self, text: str) -> str:
        return base64.b64encode(self.encrypt(text.encode())).decode()

    def decrypt_text(self, token: str) -> str:
        return self.decrypt(base64.b64decode(token)).decode(errors="replace")

    def encrypt_file(self, src: Path, dst: Path) -> Path:
        dst.write_bytes(self.encrypt(src.read_bytes()))
        return dst

    def decrypt_file(self, src: Path, dst: Path) -> Path:
        dst.write_bytes(self.decrypt(src.read_bytes()))
        return dst

    def avalanche_effect(self, data: bytes) -> float:
        if not data:
            return 0.0
        modified = bytearray(data)
        modified[0] ^= 0b00000001
        a = self.encrypt(data)
        b = self.encrypt(bytes(modified))
        return avalanche_ratio(a[-min(len(a), len(b)) :], b[-min(len(a), len(b)) :])

