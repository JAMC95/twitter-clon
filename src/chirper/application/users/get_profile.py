from __future__ import annotations

import logging
from dataclasses import dataclass

from chirper.application.dtos.results import UserResult
from chirper.domain.exceptions.domain_exceptions import UserNotFoundError
from chirper.domain.repositories.user_repository import AbstractUserRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GetUserProfileCommand:
    username: str


class GetUserProfile:
    """Use case — fetch public profile data for a given username."""

    def __init__(self, user_repo: AbstractUserRepository) -> None:
        self._user_repo = user_repo

    async def execute(self, command: GetUserProfileCommand) -> UserResult:
        user = await self._user_repo.find_by_username(command.username)
        if user is None:
            raise UserNotFoundError(command.username)
        return UserResult(
            id=user.id,
            username=user.username.value,
            email=user.email.value,
            bio=user.bio,
            followers_count=user.followers_count,
            following_count=user.following_count,
            created_at=user.created_at,
        )
