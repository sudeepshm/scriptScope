"""Small interface for the caller-supplied mock signature digest."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MockSighash:
    digest: bytes

    def message_digest(self, script_code: bytes = b"") -> bytes:
        if len(self.digest) != 32:
            raise ValueError("sighash must be exactly 32 bytes")
        return self.digest
