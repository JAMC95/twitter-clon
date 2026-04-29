from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from chirper.domain.entities.user import User
from chirper.domain.repositories.user_repository import AbstractUserRepository
from chirper.domain.value_objects.email import Email
from chirper.domain.value_objects.password import HashedPassword
from chirper.domain.value_objects.username import Username
from chirper.infrastructure.database.models import UserModel


class SQLAlchemyUserRepository(AbstractUserRepository):
    """Concrete implementation of AbstractUserRepository using SQLAlchemy 2.0."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, user: User) -> User:
        row = await self._session.get(UserModel, user.id)
        if row is None:
            row = UserModel(
                id=user.id,
                username=user.username.value,
                email=user.email.value,
                hashed_password=user.hashed_password.value,
                bio=user.bio,
                followers_count=user.followers_count,
                following_count=user.following_count,
                is_active=user.is_active,
                created_at=user.created_at,
            )
            self._session.add(row)
        else:
            row.username = user.username.value
            row.email = user.email.value
            row.hashed_password = user.hashed_password.value
            row.bio = user.bio
            row.followers_count = user.followers_count
            row.following_count = user.following_count
            row.is_active = user.is_active
        await self._session.flush()
        return _to_entity(row)

    async def find_by_id(self, user_id: UUID) -> User | None:
        row = await self._session.get(UserModel, user_id)
        return _to_entity(row) if row else None

    async def find_by_email(self, email: str) -> User | None:
        stmt = select(UserModel).where(UserModel.email == email)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        return _to_entity(row) if row else None

    async def find_by_username(self, username: str) -> User | None:
        stmt = select(UserModel).where(UserModel.username == username)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        return _to_entity(row) if row else None

    async def exists_by_email(self, email: str) -> bool:
        stmt = select(UserModel.id).where(UserModel.email == email)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def exists_by_username(self, username: str) -> bool:
        stmt = select(UserModel.id).where(UserModel.username == username)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none() is not None


def _to_entity(row: UserModel) -> User:
    return User(
        id=row.id,
        username=Username(row.username),
        email=Email(row.email),
        hashed_password=HashedPassword(row.hashed_password),
        bio=row.bio,
        followers_count=row.followers_count,
        following_count=row.following_count,
        is_active=row.is_active,
        created_at=row.created_at,
    )
