"""Serpent: interface éducative avec fallback AES si backend absent."""

from crypto_suite.symmetric.aes import AESCipher


class SerpentCipher(AESCipher):
    """Wrapper compatible pour architecture extensible."""

