from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from chirper.domain.entities.tweet import Tweet


class AbstractTweetRepository(ABC):
    """Port — defines how the application layer accesses Tweet persistence."""

    @abstractmethod
    async def save(self, tweet: Tweet) -> Tweet: ...

    @abstractmethod
    async def find_by_id(self, tweet_id: UUID) -> Tweet | None: ...

    @abstractmethod
    async def find_global(self, limit: int = 20, offset: int = 0) -> list[Tweet]: ...

    @abstractmethod
    async def find_by_author_id(
        self, author_id: UUID, limit: int = 20, offset: int = 0
    ) -> list[Tweet]: ...

    @abstractmethod
    async def find_feed_for_user(
        self, user_id: UUID, limit: int = 20, offset: int = 0
    ) -> list[Tweet]: ...

    @abstractmethod
    async def delete(self, tweet_id: UUID) -> None: ...
