"""MARS: interface éducative avec fallback AES."""

from crypto_suite.symmetric.aes import AESCipher


class MARSCipher(AESCipher):
    """Wrapper compatible pour architecture extensible."""

