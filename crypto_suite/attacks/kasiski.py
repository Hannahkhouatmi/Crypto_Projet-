"""Examen de Kasiski pour Vigenère."""

from __future__ import annotations

import math
from collections import defaultdict

from crypto_suite.utils.crypto_utils import normalize_alphabet


def kasiski_examination(ciphertext: str, ngram_size: int = 3) -> dict[str, object]:
    text = normalize_alphabet(ciphertext)
    positions: dict[str, list[int]] = defaultdict(list)
    for index in range(0, max(0, len(text) - ngram_size + 1)):
        positions[text[index : index + ngram_size]].append(index)
    distances: list[int] = []
    for seen in positions.values():
        if len(seen) > 1:
            distances.extend(b - a for a, b in zip(seen, seen[1:]))
    gcd_value = 0
    for distance in distances:
        gcd_value = math.gcd(gcd_value, distance)
    return {
        "repeated_ngrams": {k: v for k, v in positions.items() if len(v) > 1},
        "distances": distances,
        "probable_key_length": gcd_value or None,
    }

