"""Simulation MITM sur échange Diffie-Hellman."""

from __future__ import annotations

from dataclasses import dataclass

from crypto_suite.asymmetric.diffie_hellman import DiffieHellmanParty


@dataclass
class MITMSimulationResult:
    alice_bob_key_equal: bool
    alice_attacker_key_equal: bool
    bob_attacker_key_equal: bool
    explanation: str


def simulate_dh_mitm() -> MITMSimulationResult:
    alice = DiffieHellmanParty.create(512)
    bob = DiffieHellmanParty.from_parameters(alice.parameters)
    mallory_a = DiffieHellmanParty.from_parameters(alice.parameters)
    mallory_b = DiffieHellmanParty.from_parameters(alice.parameters)
    alice_key = alice.derive_key(mallory_a.public_key())
    bob_key = bob.derive_key(mallory_b.public_key())
    ma_key = mallory_a.derive_key(alice.public_key())
    mb_key = mallory_b.derive_key(bob.public_key())
    return MITMSimulationResult(
        alice_bob_key_equal=alice_key == bob_key,
        alice_attacker_key_equal=alice_key == ma_key,
        bob_attacker_key_equal=bob_key == mb_key,
        explanation="Sans authentification des clés publiques, Mallory négocie deux secrets distincts.",
    )

