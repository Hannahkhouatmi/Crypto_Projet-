"""Benchmarks symétriques."""

from __future__ import annotations

import os
import time

from crypto_suite.symmetric.aes import AESCipher


def _mbps(size: int, seconds: float) -> float:
    return (size / (1024 * 1024)) / max(seconds, 1e-9)


def benchmark_aes(size: int = 1024 * 1024) -> dict[str, float]:
    data = os.urandom(size)
    results: dict[str, float] = {}
    for mode in ("ECB", "CBC", "CTR"):
        cipher = AESCipher(os.urandom(32), mode)
        start = time.perf_counter()
        cipher.encrypt(data)
        results[f"AES-256-{mode}"] = _mbps(size, time.perf_counter() - start)
    return results

