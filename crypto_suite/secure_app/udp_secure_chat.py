"""Prototype UDP sécurisé AES-GCM."""

from __future__ import annotations

import os
import socket

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class UDPSecureChannel:
    def __init__(self, key: bytes, bind_addr: tuple[str, int]) -> None:
        self.aes = AESGCM(key)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(bind_addr)

    def send(self, message: str, target: tuple[str, int]) -> None:
        nonce = os.urandom(12)
        self.sock.sendto(nonce + self.aes.encrypt(nonce, message.encode(), None), target)

    def receive(self) -> tuple[str, tuple[str, int]]:
        payload, addr = self.sock.recvfrom(65535)
        nonce, ciphertext = payload[:12], payload[12:]
        return self.aes.decrypt(nonce, ciphertext, None).decode(), addr

