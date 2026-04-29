from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class UserResponse(BaseModel):
    id: UUID
    username: str
    email: str
    bio: str
    followers_count: int
    following_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class UserPublicResponse(BaseModel):
    """Profile data safe to expose publicly (no email)."""

    id: UUID
    username: str
    bio: str
    followers_count: int
    following_count: int
    created_at: datetime

    model_config = {"from_attributes": True}
