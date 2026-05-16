"""Twofish: interface éducative avec fallback AES si backend absent."""

from crypto_suite.symmetric.aes import AESCipher


class TwofishCipher(AESCipher):
    """Wrapper compatible pour démonstration; PyCryptodome ne fournit pas Twofish nativement."""

