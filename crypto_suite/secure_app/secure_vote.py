"""Mini système de vote électronique pédagogique."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass, field


@dataclass
class SecureVoteSystem:
    secret: bytes = field(default_factory=lambda: secrets.token_bytes(32))
    ballots: list[tuple[str, str]] = field(default_factory=list)

    def anonymize_voter(self, voter_id: str) -> str:
        return hmac.new(self.secret, voter_id.encode(), hashlib.sha256).hexdigest()

    def cast_vote(self, voter_id: str, choice: str) -> str:
        anonymous_id = self.anonymize_voter(voter_id)
        if any(existing == anonymous_id for existing, _ in self.ballots):
            raise ValueError("Vote déjà enregistré pour cet électeur.")
        receipt = hashlib.sha256(f"{anonymous_id}:{choice}:{secrets.token_hex(8)}".encode()).hexdigest()
        self.ballots.append((anonymous_id, choice))
        return receipt

    def tally(self) -> dict[str, int]:
        result: dict[str, int] = {}
        for _, choice in self.ballots:
            result[choice] = result.get(choice, 0) + 1
        return result

