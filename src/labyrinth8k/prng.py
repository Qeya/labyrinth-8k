"""Cryptographically salted deterministic PRNG for reproducible daily mazes."""

from __future__ import annotations

import hashlib
import random


def create_seeded_rng(seed: str, salt: str = "") -> tuple[random.Random, str]:
    """Derive a reproducible random.Random instance and 12-char hex fingerprint."""
    payload = f"{seed}:{salt}".encode("utf-8") if salt else seed.encode("utf-8")
    digest = hashlib.sha256(payload).hexdigest()
    numeric_seed = int(digest[:16], 16)
    return random.Random(numeric_seed), digest[:12]
