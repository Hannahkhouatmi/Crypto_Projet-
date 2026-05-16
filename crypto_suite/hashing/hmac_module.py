"""HMAC sécurisé."""

import hmac
import hashlib


def hmac_digest(key: bytes, data: bytes, algorithm: str = "sha256") -> str:
    return hmac.new(key, data, getattr(hashlib, algorithm)).hexdigest()


def compare_digest(expected: str, actual: str) -> bool:
    return hmac.compare_digest(expected, actual)

