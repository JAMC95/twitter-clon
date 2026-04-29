from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from chirper.domain.entities.tweet import Tweet
from chirper.domain.repositories.tweet_repository import AbstractTweetRepository
from chirper.domain.value_objects.tweet_content import TweetContent
from chirper.infrastructure.database.models import FollowModel, TweetModel


class SQLAlchemyTweetRepository(AbstractTweetRepository):
    """Concrete implementation of AbstractTweetRepository using SQLAlchemy 2.0."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, tweet: Tweet) -> Tweet:
        row = await self._session.get(TweetModel, tweet.id)
        if row is None:
            row = TweetModel(
                id=tweet.id,
                content=tweet.content.value,
                author_id=tweet.author_id,
                likes_count=tweet.likes_count,
                created_at=tweet.created_at,
            )
            self._session.add(row)
        else:
            row.content = tweet.content.value
            row.likes_count = tweet.likes_count
        await self._session.flush()
        return _to_entity(row)

    async def find_by_id(self, tweet_id: UUID) -> Tweet | None:
        row = await self._session.get(TweetModel, tweet_id)
        return _to_entity(row) if row else None

    async def find_global(self, limit: int = 20, offset: int = 0) -> list[Tweet]:
        stmt = (
            select(TweetModel)
            .order_by(TweetModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        return [_to_entity(row) for row in result.scalars().all()]

    async def find_by_author_id(
        self, author_id: UUID, limit: int = 20, offset: int = 0
    ) -> list[Tweet]:
        stmt = (
            select(TweetModel)
            .where(TweetModel.author_id == author_id)
            .order_by(TweetModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        return [_to_entity(row) for row in result.scalars().all()]

    async def find_feed_for_user(
        self, user_id: UUID, limit: int = 20, offset: int = 0
    ) -> list[Tweet]:
        # subquery: IDs of users that `user_id` follows
        following_subq = select(FollowModel.followed_id).where(
            FollowModel.follower_id == user_id
        )
        stmt = (
            select(TweetModel)
            .where(TweetModel.author_id.in_(following_subq))
            .order_by(TweetModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self._session.execute(stmt)
        return [_to_entity(row) for row in result.scalars().all()]

    async def delete(self, tweet_id: UUID) -> None:
        stmt = delete(TweetModel).where(TweetModel.id == tweet_id)
        await self._session.execute(stmt)
        await self._session.flush()


def _to_entity(row: TweetModel) -> Tweet:
    return Tweet(
        id=row.id,
        author_id=row.author_id,
        content=TweetContent(row.content),
        likes_count=row.likes_count,
        created_at=row.created_at,
    )
