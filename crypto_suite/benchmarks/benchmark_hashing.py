"""Benchmarks de hachage."""

from __future__ import annotations

import hashlib
import os
import time


def benchmark_hashes(size: int = 4 * 1024 * 1024) -> dict[str, float]:
    data = os.urandom(size)
    results: dict[str, float] = {}
    for name in ("md5", "sha256", "sha512"):
        start = time.perf_counter()
        getattr(hashlib, name)(data).digest()
        seconds = time.perf_counter() - start
        results[name.upper()] = (size / (1024 * 1024)) / max(seconds, 1e-9)
    return results

