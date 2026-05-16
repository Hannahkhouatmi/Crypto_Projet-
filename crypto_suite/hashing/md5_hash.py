"""MD5 pour compatibilité et démonstration de faiblesse."""

import hashlib


def md5_digest(data: bytes) -> str:
    return hashlib.md5(data, usedforsecurity=False).hexdigest()

