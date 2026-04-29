from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from chirper.domain.value_objects.email import Email
from chirper.domain.value_objects.password import HashedPassword
from chirper.domain.value_objects.username import Username


@dataclass
class User:
    """Domain entity representing a registered user."""

    username: Username
    email: Email
    hashed_password: HashedPassword
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    bio: str = ""
    followers_count: int = 0
    following_count: int = 0
    is_active: bool = True

    def deactivate(self) -> None:
        self.is_active = False

    def update_bio(self, bio: str) -> None:
        self.bio = bio

    def increment_followers(self) -> None:
        self.followers_count += 1

    def decrement_followers(self) -> None:
        self.followers_count = max(0, self.followers_count - 1)

    def increment_following(self) -> None:
        self.following_count += 1

    def decrement_following(self) -> None:
        self.following_count = max(0, self.following_count - 1)
