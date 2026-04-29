from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class TweetCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=280)


class TweetResponse(BaseModel):
    id: UUID
    content: str
    author_id: UUID
    author_username: str
    created_at: datetime
    likes_count: int

    model_config = {"from_attributes": True}
