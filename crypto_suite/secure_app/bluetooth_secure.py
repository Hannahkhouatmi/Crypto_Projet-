"""Placeholder professionnel pour communication Bluetooth sécurisée.

Le support Bluetooth dépend du système hôte. Ce module expose une interface
stable afin de brancher PyBluez/Bleak lors d'une démonstration matérielle.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class BluetoothSecureSession:
    peer_id: str
    session_key: bytes

    def pair(self) -> str:
        return f"Session Bluetooth sécurisée prête pour {self.peer_id}"

