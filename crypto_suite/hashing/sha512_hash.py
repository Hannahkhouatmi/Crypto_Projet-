"""SHA-512."""

import hashlib


def sha512_digest(data: bytes) -> str:
    return hashlib.sha512(data).hexdigest()

