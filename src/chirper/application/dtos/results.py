from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class UserResult:
    id: UUID
    username: str
    email: str
    bio: str
    followers_count: int
    following_count: int
    created_at: datetime


@dataclass(frozen=True)
class TweetResult:
    id: UUID
    content: str
    author_id: UUID
    author_username: str
    created_at: datetime
    likes_count: int


@dataclass(frozen=True)
class TokenResult:
    access_token: str
    token_type: str = "bearer"
