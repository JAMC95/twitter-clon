from __future__ import annotations

import logging
from dataclasses import dataclass

from chirper.application.dtos.results import UserResult
from chirper.application.ports.password_hasher import AbstractPasswordHasher
from chirper.domain.entities.user import User
from chirper.domain.exceptions.domain_exceptions import (
    DuplicateEmailError,
    DuplicateUsernameError,
)
from chirper.domain.repositories.user_repository import AbstractUserRepository
from chirper.domain.value_objects.email import Email
from chirper.domain.value_objects.password import HashedPassword
from chirper.domain.value_objects.username import Username

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RegisterUserCommand:
    username: str
    email: str
    password: str


class RegisterUser:
    """Use case — register a new user account."""

    def __init__(
        self,
        user_repo: AbstractUserRepository,
        password_hasher: AbstractPasswordHasher,
    ) -> None:
        self._user_repo = user_repo
        self._password_hasher = password_hasher

    async def execute(self, command: RegisterUserCommand) -> UserResult:
        email = Email(command.email)
        username = Username(command.username)

        if await self._user_repo.exists_by_email(email.value):
            raise DuplicateEmailError(email.value)

        if await self._user_repo.exists_by_username(username.value):
            raise DuplicateUsernameError(username.value)

        hashed = self._password_hasher.hash(command.password)
        user = User(
            username=username,
            email=email,
            hashed_password=HashedPassword(hashed),
        )
        saved = await self._user_repo.save(user)
        logger.info("New user registered: %s", saved.username.value)
        return _to_result(saved)


def _to_result(user: User) -> UserResult:
    return UserResult(
        id=user.id,
        username=user.username.value,
        email=user.email.value,
        bio=user.bio,
        followers_count=user.followers_count,
        following_count=user.following_count,
        created_at=user.created_at,
    )
