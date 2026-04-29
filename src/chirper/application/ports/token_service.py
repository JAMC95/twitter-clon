from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class TokenPayload:
    sub: str  # user_id as string
    username: str


class AbstractTokenService(ABC):
    """Port — JWT creation and verification abstraction."""

    @abstractmethod
    def create_access_token(self, payload: TokenPayload) -> str: ...

    @abstractmethod
    def decode_access_token(self, token: str) -> TokenPayload: ...
