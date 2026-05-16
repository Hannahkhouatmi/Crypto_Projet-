"""Transport TCP (SSL), UDP et Bluetooth RFCOMM."""

from __future__ import annotations

import base64
import json
import logging
import socket
import ssl
import threading
from typing import Callable, Optional

from crypto_suite.secure_app.protocol import (
    SecureChannel,
    SecureIdentity,
    exchange_handshake_initiator,
    exchange_handshake_responder,
)

logger = logging.getLogger(__name__)


def send_frame(sock: socket.socket, payload: bytes) -> None:
    sock.sendall(len(payload).to_bytes(4, "big") + payload)


def recv_frame(sock: socket.socket) -> bytes:
    raw_len = b""
    while len(raw_len) < 4:
        chunk = sock.recv(4 - len(raw_len))
        if not chunk:
            raise ConnectionError("Connexion fermée")
        raw_len += chunk
    length = int.from_bytes(raw_len, "big")
    data = bytearray()
    while len(data) < length:
        chunk = sock.recv(length - len(data))
        if not chunk:
            raise ConnectionError("Connexion fermée")
        data.extend(chunk)
    return bytes(data)


class SecureTCPManager:
    """Exercice 6.1 — TCP/IP (+ TLS optionnel) + RSA/AES + signature."""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 9443,
        use_ssl: bool = False,
    ) -> None:
        self.host = host
        self.port = port
        self.use_ssl = use_ssl
        self.channel: Optional[SecureChannel] = None
        self.identity = SecureIdentity.generate()
        self._sock: Optional[socket.socket] = None
        self._running = False
        self.on_message: Optional[Callable[[str], None]] = None
        self.on_log: Optional[Callable[[str], None]] = None

    def _log(self, msg: str) -> None:
        logger.info(msg)
        if self.on_log:
            self.on_log(msg)

    def _maybe_ssl(self, sock: socket.socket, server: bool) -> socket.socket:
        if not self.use_ssl:
            return sock
        if server:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        else:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx.wrap_socket(sock, server_side=server)  # type: ignore[return-value]

    def start_server(self) -> None:
        def _run():
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind((self.host, self.port))
            srv.listen(1)
            self._log(f"[6.1 TCP] Écoute {self.host}:{self.port} SSL={self.use_ssl}")
            conn, addr = srv.accept()
            conn = self._maybe_ssl(conn, server=True)
            self._sock = conn
            self._log(f"Client: {addr}")
            send_frame(conn, json.dumps({
                "type": "server_hello",
                "public_pem": base64.b64encode(self.identity.public_pem()).decode(),
            }).encode())
            hs_raw = recv_frame(conn)
            hs = json.loads(hs_raw.decode())
            self.channel = exchange_handshake_responder(
                self.identity, hs, "B"
            )
            send_frame(conn, json.dumps({"type": "handshake_ack", "ok": True}).encode())
            self._recv_loop(conn)

        self._running = True
        threading.Thread(target=_run, daemon=True).start()

    def connect_client(self) -> None:
        def _run():
            sock = socket.create_connection((self.host, self.port))
            sock = self._maybe_ssl(sock, server=False)
            self._sock = sock
            hello = json.loads(recv_frame(sock).decode())
            peer_pub = base64.b64decode(hello["public_pem"])
            hs_out = exchange_handshake_initiator(self.identity, peer_pub)
            self.channel = hs_out["_channel"]
            send_frame(sock, json.dumps({
                "type": "handshake",
                "public_pem": hs_out["public_pem"],
                "wrapped_key": hs_out["wrapped_key"],
            }).encode())
            ack = json.loads(recv_frame(sock).decode())
            self._log(f"Handshake: {ack}")
            self._recv_loop(sock)

        self._running = True
        threading.Thread(target=_run, daemon=True).start()

    def _recv_loop(self, sock: socket.socket) -> None:
        while self._running and self.channel:
            try:
                packet = recv_frame(sock)
                try:
                    ctrl = json.loads(packet.decode())
                    if isinstance(ctrl, dict) and ctrl.get("type") in (
                        "server_hello",
                        "handshake",
                        "handshake_ack",
                    ):
                        continue
                except json.JSONDecodeError:
                    pass
                text = self.channel.unpack_message(packet)
                if self.on_message:
                    self.on_message(text)
            except Exception as e:
                self._log(f"Fin réception: {e}")
                break

    def send(self, message: str) -> None:
        if not self.channel or not self._sock:
            raise RuntimeError("Canal non prêt — lancer serveur ou client")
        send_frame(self._sock, self.channel.pack_message(message))
        self._log(f"→ {message[:80]}")

    def stop(self) -> None:
        self._running = False
        if self._sock:
            try:
                self._sock.close()
            except OSError:
                pass


class SecureUDPManager:
    """Exercice 6.3 — UDP/Wi-Fi avec enveloppes signées AES+RSA."""

    def __init__(self, host: str = "127.0.0.1", port: int = 9555) -> None:
        self.host = host
        self.port = port
        self.identity = SecureIdentity.generate()
        self.channel: Optional[SecureChannel] = None
        self._running = False
        self.on_message: Optional[Callable[[str], None]] = None
        self.on_log: Optional[Callable[[str], None]] = None

    def _log(self, msg: str) -> None:
        if self.on_log:
            self.on_log(msg)

    def init_channel(self, peer_public_pem: Optional[bytes] = None) -> None:
        peer = peer_public_pem or self.identity.public_pem()
        hs = exchange_handshake_initiator(self.identity, peer)
        self.channel = hs["_channel"]

    def start_listener(self) -> None:
        if not self.channel:
            self.init_channel()

        def _run():
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.bind((self.host, self.port))
            self._running = True
            self._log(f"[6.3 UDP] Écoute {self.host}:{self.port}")
            while self._running:
                try:
                    sock.settimeout(1.0)
                    data, addr = sock.recvfrom(65535)
                    text = self.channel.unpack_message(data)  # type: ignore[union-attr]
                    if self.on_message:
                        self.on_message(f"[{addr[0]}:{addr[1]}] {text}")
                except socket.timeout:
                    continue
                except Exception as e:
                    self._log(str(e))

        threading.Thread(target=_run, daemon=True).start()

    def send(self, message: str, target_host: str = "127.0.0.1") -> None:
        if not self.channel:
            self.init_channel()
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        packet = self.channel.pack_message(message)  # type: ignore[union-attr]
        sock.sendto(packet, (target_host, self.port))
        self._log(f"UDP → {target_host}:{self.port}")

    def stop(self) -> None:
        self._running = False


class SecureBluetoothManager:
    """Exercice 6.2 — RFCOMM PyBluez ou simulation TCP."""

    def __init__(self, rfcomm_port: int = 4) -> None:
        self.rfcomm_port = rfcomm_port
        self._tcp = SecureTCPManager("127.0.0.1", 9560)
        self._bt_available = False
        self.on_message: Optional[Callable[[str], None]] = None
        self.on_log: Optional[Callable[[str], None]] = None
        try:
            import bluetooth  # noqa: F401
            self._bt_available = True
        except ImportError:
            pass

    def _log(self, msg: str) -> None:
        if self.on_log:
            self.on_log(msg)

    def start_server(self) -> None:
        if self._bt_available:
            self._log("[6.2 BT] Démarrage RFCOMM — installer PyBluez sur Linux")
            threading.Thread(target=self._bt_server, daemon=True).start()
        else:
            self._log("[6.2 BT] Simulation RFCOMM via TCP :9560")
            self._tcp.on_log = self.on_log
            self._tcp.on_message = self.on_message
            self._tcp.start_server()

    def connect(self, address: str = "127.0.0.1") -> None:
        if self._bt_available:
            threading.Thread(
                target=lambda: self._bt_client(address), daemon=True
            ).start()
        else:
            self._tcp.host = address if address != "simulation" else "127.0.0.1"
            self._tcp.on_log = self.on_log
            self._tcp.on_message = self.on_message
            self._tcp.connect_client()

    def send(self, message: str) -> None:
        if self._bt_available:
            self._log("Envoi BT (configurer socket RFCOMM)")
        else:
            self._tcp.send(message)

    def _bt_server(self) -> None:
        import bluetooth  # type: ignore

        server = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
        server.bind(("", self.rfcomm_port))
        server.listen(1)
        self._log(f"RFCOMM port {self.rfcomm_port}")
        client, info = server.accept()
        self._log(f"Connecté: {info}")
        while True:
            data = client.recv(4096)
            if not data:
                break
            if self.on_message:
                self.on_message(data.decode(errors="replace"))

    def _bt_client(self, address: str) -> None:
        import bluetooth  # type: ignore

        sock = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
        sock.connect((address, self.rfcomm_port))
        self._log(f"BT connecté {address}")
