from __future__ import annotations

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from chirper.application.exceptions.application_exceptions import (
    InvalidTokenError,
    TokenExpiredError,
)
from chirper.application.ports.password_hasher import AbstractPasswordHasher
from chirper.application.ports.token_service import AbstractTokenService
from chirper.domain.entities.user import User
from chirper.domain.repositories.follow_repository import AbstractFollowRepository
from chirper.domain.repositories.tweet_repository import AbstractTweetRepository
from chirper.domain.repositories.user_repository import AbstractUserRepository
from chirper.infrastructure.database.connection import get_db_session
from chirper.infrastructure.database.repositories.follow_repository import (
    SQLAlchemyFollowRepository,
)
from chirper.infrastructure.database.repositories.tweet_repository import (
    SQLAlchemyTweetRepository,
)
from chirper.infrastructure.database.repositories.user_repository import (
    SQLAlchemyUserRepository,
)
from chirper.infrastructure.security.password_hasher import BcryptPasswordHasher
from chirper.infrastructure.security.token_service import JoseTokenService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# ── Session ────────────────────────────────────────────────────────────────────

DbSession = Annotated[AsyncSession, Depends(get_db_session)]


# ── Repositories ───────────────────────────────────────────────────────────────


def get_user_repository(session: DbSession) -> AbstractUserRepository:
    return SQLAlchemyUserRepository(session)


def get_tweet_repository(session: DbSession) -> AbstractTweetRepository:
    return SQLAlchemyTweetRepository(session)


def get_follow_repository(session: DbSession) -> AbstractFollowRepository:
    return SQLAlchemyFollowRepository(session)


UserRepo = Annotated[AbstractUserRepository, Depends(get_user_repository)]
TweetRepo = Annotated[AbstractTweetRepository, Depends(get_tweet_repository)]
FollowRepo = Annotated[AbstractFollowRepository, Depends(get_follow_repository)]


# ── Services ──────────────────────────────────────────────────────────────────


def get_password_hasher() -> AbstractPasswordHasher:
    return BcryptPasswordHasher()


def get_token_service() -> AbstractTokenService:
    return JoseTokenService()


PasswordHasher = Annotated[AbstractPasswordHasher, Depends(get_password_hasher)]
TokenService = Annotated[AbstractTokenService, Depends(get_token_service)]


# ── Auth ──────────────────────────────────────────────────────────────────────


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    user_repo: UserRepo,
    token_service: TokenService,
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = token_service.decode_access_token(token)
    except (InvalidTokenError, TokenExpiredError) as exc:
        raise credentials_exception from exc

    from uuid import UUID

    user = await user_repo.find_by_id(UUID(payload.sub))
    if user is None or not user.is_active:
        raise credentials_exception
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
