from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from chirper.domain.value_objects.tweet_content import TweetContent


@dataclass
class Tweet:
    """Domain entity representing a tweet."""

    author_id: UUID
    content: TweetContent
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    likes_count: int = 0

    def like(self) -> None:
        self.likes_count += 1

    def unlike(self) -> None:
        self.likes_count = max(0, self.likes_count - 1)
