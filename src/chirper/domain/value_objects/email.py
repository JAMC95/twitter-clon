from __future__ import annotations

import re
from dataclasses import dataclass

from chirper.domain.exceptions.domain_exceptions import InvalidEmailError


@dataclass(frozen=True)
class Email:
    """Value Object — email address guaranteed to be valid."""

    value: str

    _PATTERN: str = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"

    def __post_init__(self) -> None:
        if not re.match(self._PATTERN, self.value):
            raise InvalidEmailError(self.value)

    def __str__(self) -> str:
        return self.value
