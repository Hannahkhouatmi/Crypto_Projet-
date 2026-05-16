"""RC6: interface éducative avec fallback AES."""

from crypto_suite.symmetric.aes import AESCipher


class RC6Cipher(AESCipher):
    """Wrapper compatible pour architecture extensible."""

