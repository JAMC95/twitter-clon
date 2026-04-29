from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from chirper.domain.entities.follow import Follow
from chirper.domain.repositories.follow_repository import AbstractFollowRepository
from chirper.infrastructure.database.models import FollowModel


class SQLAlchemyFollowRepository(AbstractFollowRepository):
    """Concrete implementation of AbstractFollowRepository using SQLAlchemy 2.0."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, follow: Follow) -> Follow:
        row = FollowModel(
            id=follow.id,
            follower_id=follow.follower_id,
            followed_id=follow.followed_id,
            created_at=follow.created_at,
        )
        self._session.add(row)
        await self._session.flush()
        return Follow(
            id=row.id,
            follower_id=row.follower_id,
            followed_id=row.followed_id,
            created_at=row.created_at,
        )

    async def delete(self, follower_id: UUID, followed_id: UUID) -> None:
        stmt = delete(FollowModel).where(
            FollowModel.follower_id == follower_id,
            FollowModel.followed_id == followed_id,
        )
        await self._session.execute(stmt)
        await self._session.flush()

    async def exists(self, follower_id: UUID, followed_id: UUID) -> bool:
        stmt = select(FollowModel.id).where(
            FollowModel.follower_id == follower_id,
            FollowModel.followed_id == followed_id,
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def find_following_ids(self, user_id: UUID) -> list[UUID]:
        stmt = select(FollowModel.followed_id).where(FollowModel.follower_id == user_id)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())
