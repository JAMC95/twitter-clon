from __future__ import annotations

import logging
from dataclasses import dataclass
from uuid import UUID

from chirper.domain.entities.follow import Follow
from chirper.domain.exceptions.domain_exceptions import (
    AlreadyFollowingError,
    UnauthorizedError,
    UserNotFoundError,
)
from chirper.domain.repositories.follow_repository import AbstractFollowRepository
from chirper.domain.repositories.user_repository import AbstractUserRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class FollowUserCommand:
    follower_id: UUID
    target_username: str


class FollowUser:
    """Use case — follow another user."""

    def __init__(
        self,
        user_repo: AbstractUserRepository,
        follow_repo: AbstractFollowRepository,
    ) -> None:
        self._user_repo = user_repo
        self._follow_repo = follow_repo

    async def execute(self, command: FollowUserCommand) -> None:
        target = await self._user_repo.find_by_username(command.target_username)
        if target is None:
            raise UserNotFoundError(command.target_username)

        if target.id == command.follower_id:
            raise UnauthorizedError("You cannot follow yourself")

        if await self._follow_repo.exists(command.follower_id, target.id):
            raise AlreadyFollowingError(command.target_username)

        follow = Follow(follower_id=command.follower_id, followed_id=target.id)
        await self._follow_repo.save(follow)

        # Update denormalised counters on the User aggregate
        follower = await self._user_repo.find_by_id(command.follower_id)
        if follower:
            follower.increment_following()
            await self._user_repo.save(follower)

        target.increment_followers()
        await self._user_repo.save(target)

        logger.info(
            "User %s now follows %s", command.follower_id, target.username.value
        )
