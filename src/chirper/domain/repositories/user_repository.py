from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from chirper.domain.entities.user import User


class AbstractUserRepository(ABC):
    """Port — defines how the application layer accesses User persistence."""

    @abstractmethod
    async def save(self, user: User) -> User: ...

    @abstractmethod
    async def find_by_id(self, user_id: UUID) -> User | None: ...

    @abstractmethod
    async def find_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    async def find_by_username(self, username: str) -> User | None: ...

    @abstractmethod
    async def exists_by_email(self, email: str) -> bool: ...

    @abstractmethod
    async def exists_by_username(self, username: str) -> bool: ...
