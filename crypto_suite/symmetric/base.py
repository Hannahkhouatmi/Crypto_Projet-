"""Moteur symétrique unifié (modes ECB, CBC, CTR)."""

from __future__ import annotations

import enum
from abc import ABC, abstractmethod
from typing import Optional, Tuple

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

from crypto_suite.utils.crypto_utils import avalanche_ratio, generate_iv


class CipherMode(enum.Enum):
    """Modes de opération supportés."""

    ECB = "ECB"
    CBC = "CBC"
    CTR = "CTR"


class SymmetricCipherBase(ABC):
    """Interface abstraite pour les chiffrements par blocs."""

    name: str = "base"
    block_size: int = 16
    key_sizes: Tuple[int, ...] = (16,)

    @abstractmethod
    def _create_cipher(self, key: bytes, mode: CipherMode, iv: Optional[bytes]):
        """Instancie le cipher PyCryptodome."""
        ...

    def encrypt(
        self,
        plaintext: bytes,
        key: bytes,
        mode: CipherMode = CipherMode.CBC,
        iv: Optional[bytes] = None,
    ) -> Tuple[bytes, bytes]:
        """
        Chiffre des données.

        Returns:
            (ciphertext, iv_utilisé)
        """
        if len(key) not in self.key_sizes:
            raise ValueError(f"Taille de clé invalide pour {self.name}: {len(key)}")
        if mode == CipherMode.ECB:
            cipher = self._create_cipher(key, mode, None)
            ct = cipher.encrypt(pad(plaintext, self.block_size))
            return ct, b""
        if mode == CipherMode.CBC:
            iv = iv or generate_iv(self.block_size)
            cipher = self._create_cipher(key, mode, iv)
            return cipher.encrypt(pad(plaintext, self.block_size)), iv
        if mode == CipherMode.CTR:
            iv = iv or generate_iv(8)
            cipher = self._create_cipher(key, mode, iv)
            return cipher.encrypt(plaintext), iv
        raise ValueError(f"Mode non supporté: {mode}")

    def decrypt(
        self,
        ciphertext: bytes,
        key: bytes,
        mode: CipherMode = CipherMode.CBC,
        iv: Optional[bytes] = None,
    ) -> bytes:
        """Déchiffre des données."""
        if mode == CipherMode.ECB:
            cipher = self._create_cipher(key, mode, None)
            return unpad(cipher.decrypt(ciphertext), self.block_size)
        if mode == CipherMode.CBC:
            if not iv:
                raise ValueError("IV requis pour CBC")
            cipher = self._create_cipher(key, mode, iv)
            return unpad(cipher.decrypt(ciphertext), self.block_size)
        if mode == CipherMode.CTR:
            if not iv:
                raise ValueError("Nonce requis pour CTR")
            cipher = self._create_cipher(key, mode, iv)
            return cipher.decrypt(ciphertext)
        raise ValueError(f"Mode non supporté: {mode}")

    def avalanche_test(self, plaintext: bytes, key: bytes) -> float:
        """Mesure l'effet avalanche en modifiant 1 bit du plaintext."""
        if not plaintext:
            plaintext = b"\x00" * self.block_size
        ct1, iv = self.encrypt(plaintext, key)
        modified = bytearray(plaintext)
        modified[0] ^= 0x01
        ct2, _ = self.encrypt(bytes(modified), key, iv=iv if iv else None)
        min_len = min(len(ct1), len(ct2))
        return avalanche_ratio(ct1[:min_len], ct2[:min_len])


class BlockCipherEngine(SymmetricCipherBase):
    """Implémentation générique via PyCryptodome."""

    def __init__(
        self,
        name: str,
        module_name: str,
        key_sizes: Tuple[int, ...] = (16,),
        block_size: int = 16,
    ) -> None:
        self.name = name
        self.key_sizes = key_sizes
        self.block_size = block_size
        self._module = module_name

    def _create_cipher(self, key: bytes, mode: CipherMode, iv: Optional[bytes]):
        mod = __import__(f"Crypto.Cipher.{self._module}", fromlist=[self._module])
        cipher_cls = getattr(mod, self._module)
        if mode == CipherMode.ECB:
            return cipher_cls.new(key, cipher_cls.MODE_ECB)
        if mode == CipherMode.CBC:
            return cipher_cls.new(key, cipher_cls.MODE_CBC, iv=iv)
        if mode == CipherMode.CTR:
            return cipher_cls.new(key, cipher_cls.MODE_CTR, nonce=iv)
        raise ValueError(mode)


# Instances préconfigurées
def _engine(name: str, mod: str, keys: Tuple[int, ...], block: int = 16) -> BlockCipherEngine:
    return BlockCipherEngine(name, mod, keys, block)
