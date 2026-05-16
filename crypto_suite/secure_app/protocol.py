"""
Protocole de communication sécurisée A ↔ B.

Garanties :
- Confidentialité : AES-256-GCM
- Authenticité : signature RSA-PSS sur l'enveloppe
- Intégrité : tag GCM + HMAC-SHA256 sur métadonnées
"""

from __future__ import annotations

import base64
import json
import os
import time
from dataclasses import dataclass
from typing import Any, Optional, Tuple

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
import hashlib
import hmac as hmac_lib


@dataclass
class SecureIdentity:
    """Paire RSA d'une entité (A ou B)."""

    private_key: rsa.RSAPrivateKey

    @classmethod
    def generate(cls, bits: int = 2048) -> "SecureIdentity":
        return cls(
            rsa.generate_private_key(public_exponent=65537, key_size=bits)
        )

    def public_pem(self) -> bytes:
        return self.private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )

    def sign(self, data: bytes) -> bytes:
        return self.private_key.sign(
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )

    @staticmethod
    def verify(public_pem: bytes, data: bytes, signature: bytes) -> bool:
        pub = serialization.load_pem_public_key(public_pem)
        try:
            pub.verify(  # type: ignore[union-attr]
                signature,
                data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH,
                ),
                hashes.SHA256(),
            )
            return True
        except (InvalidSignature, ValueError, TypeError):
            return False


class SecureChannel:
    """
    Canal sécurisé après échange de clés.

    Session : clé AES dérivée + clé publique distante pour signatures.
    """

    def __init__(
        self,
        identity: SecureIdentity,
        session_key: bytes,
        peer_public_pem: bytes,
        entity_name: str = "A",
    ) -> None:
        self.identity = identity
        self.session_key = session_key
        self.peer_public_pem = peer_public_pem
        self.entity_name = entity_name
        self._aes = AESGCM(session_key)
        self._seq = 0

    @staticmethod
    def derive_session_key(shared_secret: bytes) -> bytes:
        return HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=None,
            info=b"crypto-suite-secure-channel-v1",
        ).derive(shared_secret)

    @staticmethod
    def wrap_session_key_for_peer(
        identity: SecureIdentity, session_key: bytes, peer_public_pem: bytes
    ) -> bytes:
        """Chiffre la clé de session avec RSA-OAEP (destinataire = peer)."""
        pub = serialization.load_pem_public_key(peer_public_pem)
        return pub.encrypt(  # type: ignore[union-attr]
            session_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )

    @staticmethod
    def unwrap_session_key(identity: SecureIdentity, wrapped: bytes) -> bytes:
        return identity.private_key.decrypt(
            wrapped,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )

    @classmethod
    def init_as_initiator(
        cls, identity: SecureIdentity, peer_public_pem: bytes, name: str = "A"
    ) -> Tuple["SecureChannel", bytes]:
        """A génère la clé de session et la renvoie chiffrée pour B."""
        session_key = AESGCM.generate_key(bit_length=256)
        wrapped = cls.wrap_session_key_for_peer(identity, session_key, peer_public_pem)
        return cls(identity, session_key, peer_public_pem, name), wrapped

    @classmethod
    def init_as_responder(
        cls,
        identity: SecureIdentity,
        wrapped_key: bytes,
        peer_public_pem: bytes,
        name: str = "B",
    ) -> "SecureChannel":
        session_key = cls.unwrap_session_key(identity, wrapped_key)
        return cls(identity, session_key, peer_public_pem, name)

    def _hmac_meta(self, meta: bytes) -> str:
        return hmac_lib.new(
            self.session_key, meta, hashlib.sha256
        ).hexdigest()

    def pack_message(self, plaintext: str) -> bytes:
        """Construit une enveloppe signée (confidentialité + intégrité + authenticité)."""
        self._seq += 1
        nonce = os.urandom(12)
        ciphertext = self._aes.encrypt(nonce, plaintext.encode("utf-8"), None)
        meta = json.dumps(
            {
                "from": self.entity_name,
                "seq": self._seq,
                "ts": time.time(),
                "nonce": base64.b64encode(nonce).decode(),
            },
            sort_keys=True,
        ).encode()
        hmac_tag = self._hmac_meta(meta)
        body = json.dumps(
            {
                "meta": meta.decode(),
                "hmac": hmac_tag,
                "ciphertext": base64.b64encode(ciphertext).decode(),
            }
        ).encode()
        signature = self.identity.sign(body)
        envelope = {
            "body": base64.b64encode(body).decode(),
            "signature": base64.b64encode(signature).decode(),
            "signer_pub": base64.b64encode(self.identity.public_pem()).decode(),
        }
        return json.dumps(envelope).encode()

    def unpack_message(self, packet: bytes) -> str:
        """Vérifie signature/HMAC et déchiffre."""
        envelope = json.loads(packet.decode())
        body = base64.b64decode(envelope["body"])
        signature = base64.b64decode(envelope["signature"])
        signer_pub = base64.b64decode(envelope["signer_pub"])

        if signer_pub != self.peer_public_pem:
            raise ValueError("Authenticité : clé publique inattendue")

        if not SecureIdentity.verify(signer_pub, body, signature):
            raise ValueError("Authenticité : signature RSA invalide")

        payload = json.loads(body.decode())
        meta = payload["meta"].encode()
        if not hmac_lib.compare_digest(
            self._hmac_meta(meta), payload["hmac"]
        ):
            raise ValueError("Intégrité : HMAC invalide")

        meta_obj = json.loads(meta.decode())
        nonce = base64.b64decode(meta_obj["nonce"])
        ciphertext = base64.b64decode(payload["ciphertext"])
        return self._aes.decrypt(nonce, ciphertext, None).decode("utf-8")


def exchange_handshake_initiator(identity: SecureIdentity, peer_public_pem: bytes) -> dict:
    """Paquet handshake envoyé par le client vers le serveur."""
    channel, wrapped = SecureChannel.init_as_initiator(identity, peer_public_pem, "A")
    return {
        "type": "handshake",
        "public_pem": base64.b64encode(identity.public_pem()).decode(),
        "wrapped_key": base64.b64encode(wrapped).decode(),
        "_channel": channel,
    }


def exchange_handshake_responder(
    identity: SecureIdentity, handshake: dict, name: str = "B"
) -> SecureChannel:
    peer_pub = base64.b64decode(handshake["public_pem"])
    wrapped = base64.b64decode(handshake["wrapped_key"])
    return SecureChannel.init_as_responder(identity, wrapped, peer_pub, name)
