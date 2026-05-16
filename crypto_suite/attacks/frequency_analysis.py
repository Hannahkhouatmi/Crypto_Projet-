"""Analyse fréquentielle."""

from __future__ import annotations

import string
from collections import Counter

from crypto_suite.utils.crypto_utils import normalize_alphabet


def letter_histogram(text: str) -> dict[str, int]:
    clean = normalize_alphabet(text)
    counts = Counter(clean)
    return {letter: counts.get(letter, 0) for letter in string.ascii_uppercase}


def chi_squared_english(text: str) -> float:
    from crypto_suite.utils.crypto_utils import english_frequency

    clean = normalize_alphabet(text)
    if not clean:
        return float("inf")
    counts = Counter(clean)
    expected = english_frequency()
    return sum(((counts.get(ch, 0) - expected[ch] * len(clean)) ** 2) / (expected[ch] * len(clean)) for ch in expected)

