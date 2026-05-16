"""Chat TCP sécurisé AES-GCM avec socket et threading.

Usage:
    python -m crypto_suite.secure_app.tcp_secure_chat --server
    python -m crypto_suite.secure_app.tcp_secure_chat --client
"""

from __future__ import annotations

import argparse
import base64
import os
import socket
import threading

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def send_frame(sock: socket.socket, payload: bytes) -> None:
    sock.sendall(len(payload).to_bytes(4, "big") + payload)


def recv_frame(sock: socket.socket) -> bytes:
    length = int.from_bytes(sock.recv(4), "big")
    chunks = bytearray()
    while len(chunks) < length:
        chunk = sock.recv(length - len(chunks))
        if not chunk:
            raise ConnectionError("Connexion fermée.")
        chunks.extend(chunk)
    return bytes(chunks)


class SecureChatPeer:
    def __init__(self, sock: socket.socket, key: bytes) -> None:
        self.sock = sock
        self.aes = AESGCM(key)

    def send_message(self, message: str) -> None:
        nonce = os.urandom(12)
        send_frame(self.sock, nonce + self.aes.encrypt(nonce, message.encode(), None))

    def receive_loop(self) -> None:
        while True:
            payload = recv_frame(self.sock)
            nonce, ciphertext = payload[:12], payload[12:]
            print("peer>", self.aes.decrypt(nonce, ciphertext, None).decode())


def handle_chat(sock: socket.socket, key: bytes) -> None:
    peer = SecureChatPeer(sock, key)
    threading.Thread(target=peer.receive_loop, daemon=True).start()
    while True:
        peer.send_message(input("> "))


def run_server(host: str, port: int) -> None:
    key = AESGCM.generate_key(bit_length=256)
    print("Session key:", base64.b64encode(key).decode())
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen(1)
        print(f"TCP secure chat listening on {host}:{port}")
        conn, _ = server.accept()
        send_frame(conn, key)
        handle_chat(conn, key)


def run_client(host: str, port: int) -> None:
    with socket.create_connection((host, port)) as sock:
        key = recv_frame(sock)
        handle_chat(sock, key)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--server", action="store_true")
    parser.add_argument("--client", action="store_true")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9443)
    args = parser.parse_args()
    if args.server:
        run_server(args.host, args.port)
    elif args.client:
        run_client(args.host, args.port)
    else:
        parser.error("Choisir --server ou --client")


if __name__ == "__main__":
    main()

