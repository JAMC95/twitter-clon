from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HashedPassword:
    """Value Object — wraps an already-hashed password string.

    Raw passwords are never stored; hashing happens in the infrastructure layer.
    """

    value: str

    def __str__(self) -> str:
        return self.value
