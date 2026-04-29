from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from chirper.domain.entities.follow import Follow


class AbstractFollowRepository(ABC):
    """Port — defines how the application layer accesses Follow persistence."""

    @abstractmethod
    async def save(self, follow: Follow) -> Follow: ...

    @abstractmethod
    async def delete(self, follower_id: UUID, followed_id: UUID) -> None: ...

    @abstractmethod
    async def exists(self, follower_id: UUID, followed_id: UUID) -> bool: ...

    @abstractmethod
    async def find_following_ids(self, user_id: UUID) -> list[UUID]: ...
