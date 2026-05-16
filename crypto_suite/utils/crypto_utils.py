"""Fonctions cryptographiques utilitaires partagées."""

from __future__ import annotations

import os
import string
from typing import Dict, Iterable, List, Union

BytesLike = Union[bytes, bytearray]


def generate_iv(size: int = 16) -> bytes:
    """Génère un vecteur d'initialisation aléatoire cryptographiquement sûr."""
    return os.urandom(size)


def pkcs7_pad(data: bytes, block_size: int = 16) -> bytes:
    """Applique le padding PKCS#7."""
    pad_len = block_size - (len(data) % block_size)
    return data + bytes([pad_len] * pad_len)


def pkcs7_unpad(data: bytes, block_size: int = 16) -> bytes:
    """Retire le padding PKCS#7."""
    if not data or len(data) % block_size != 0:
        raise ValueError("Données invalides pour PKCS#7 unpad")
    pad_len = data[-1]
    if pad_len < 1 or pad_len > block_size:
        raise ValueError("Padding PKCS#7 invalide")
    if data[-pad_len:] != bytes([pad_len] * pad_len):
        raise ValueError("Padding PKCS#7 incohérent")
    return data[:-pad_len]


def avalanche_ratio(a: BytesLike, b: BytesLike) -> float:
    """
    Calcule le taux de bits différents entre deux buffers (effet avalanche).

    Returns:
        Ratio entre 0.0 et 1.0.
    """
    if len(a) != len(b):
        raise ValueError("Les buffers doivent avoir la même longueur")
    if not a:
        return 0.0
    diff_bits = sum((x ^ y).bit_count() for x, y in zip(a, b))
    return diff_bits / (len(a) * 8)


def coincidence_index(text: str) -> float:
    """
    Indice de coïncidence pour analyse de chiffrement classique.

    IC ≈ 0.067 pour l'anglais, ≈ 0.038 pour texte aléatoire.
    """
    letters = [c.upper() for c in text if c.isalpha()]
    n = len(letters)
    if n <= 1:
        return 0.0
    freq: Dict[str, int] = {}
    for c in letters:
        freq[c] = freq.get(c, 0) + 1
    return sum(f * (f - 1) for f in freq.values()) / (n * (n - 1))


def english_frequency() -> Dict[str, float]:
    """Fréquences relatives des lettres en anglais (référence Kasiski / fréquence)."""
    return {
        "A": 0.08167, "B": 0.01492, "C": 0.02782, "D": 0.04253,
        "E": 0.12702, "F": 0.02228, "G": 0.02015, "H": 0.06094,
        "I": 0.06966, "J": 0.00153, "K": 0.00772, "L": 0.04025,
        "M": 0.02406, "N": 0.06749, "O": 0.07507, "P": 0.01929,
        "Q": 0.00095, "R": 0.05987, "S": 0.06327, "T": 0.09056,
        "U": 0.02758, "V": 0.00978, "W": 0.02360, "X": 0.00150,
        "Y": 0.01974, "Z": 0.00074,
    }


def normalize_alphabet(text: str, alphabet: str = string.ascii_uppercase) -> str:
    """Ne conserve que les caractères de l'alphabet donné."""
    alpha_set = set(alphabet)
    return "".join(c.upper() for c in text if c.upper() in alpha_set)


def xor_bytes(a: bytes, b: bytes) -> bytes:
    """XOR byte à byte (tronque à la longueur minimale)."""
    length = min(len(a), len(b))
    return bytes(x ^ y for x, y in zip(a[:length], b[:length]))


def hamming_distance(a: bytes, b: bytes) -> int:
    """Distance de Hamming entre deux séquences d'octets."""
    return sum((x ^ y).bit_count() for x, y in zip(a, b))
