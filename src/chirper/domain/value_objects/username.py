from __future__ import annotations

import re
from dataclasses import dataclass

from chirper.domain.exceptions.domain_exceptions import InvalidUsernameError


@dataclass(frozen=True)
class Username:
    """Value Object — validated Twitter-style username."""

    value: str

    _PATTERN: str = r"^[a-zA-Z0-9_]{3,30}$"

    def __post_init__(self) -> None:
        if not re.match(self._PATTERN, self.value):
            raise InvalidUsernameError(self.value)

    def __str__(self) -> str:
        return self.value
