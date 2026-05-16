"""Benchmarks asymétriques."""

from __future__ import annotations

import time

from crypto_suite.asymmetric.rsa import RSAHybridCipher
from crypto_suite.signatures.ecdsa_signature import ECDSASignature


def benchmark_asymmetric() -> dict[str, float]:
    data = b"crypto-suite benchmark payload"
    start = time.perf_counter()
    rsa = RSAHybridCipher.generate()
    token = rsa.encrypt(data)
    rsa.decrypt(token)
    rsa_ms = (time.perf_counter() - start) * 1000

    signer = ECDSASignature()
    start = time.perf_counter()
    signature = signer.sign(data)
    signer.verify(data, signature)
    ecdsa_ms = (time.perf_counter() - start) * 1000
    return {"RSA hybrid roundtrip ms": rsa_ms, "ECDSA sign+verify ms": ecdsa_ms}

