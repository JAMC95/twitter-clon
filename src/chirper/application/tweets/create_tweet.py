from __future__ import annotations

import logging
from dataclasses import dataclass
from uuid import UUID

from chirper.application.dtos.results import TweetResult
from chirper.domain.entities.tweet import Tweet
from chirper.domain.exceptions.domain_exceptions import UserNotFoundError
from chirper.domain.repositories.tweet_repository import AbstractTweetRepository
from chirper.domain.repositories.user_repository import AbstractUserRepository
from chirper.domain.value_objects.tweet_content import TweetContent

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CreateTweetCommand:
    author_id: UUID
    content: str


class CreateTweet:
    """Use case — publish a new tweet."""

    def __init__(
        self,
        tweet_repo: AbstractTweetRepository,
        user_repo: AbstractUserRepository,
    ) -> None:
        self._tweet_repo = tweet_repo
        self._user_repo = user_repo

    async def execute(self, command: CreateTweetCommand) -> TweetResult:
        author = await self._user_repo.find_by_id(command.author_id)
        if author is None:
            raise UserNotFoundError(str(command.author_id))

        tweet = Tweet(
            author_id=command.author_id,
            content=TweetContent(command.content),
        )
        saved = await self._tweet_repo.save(tweet)
        logger.info("Tweet created by %s", author.username.value)
        return TweetResult(
            id=saved.id,
            content=saved.content.value,
            author_id=saved.author_id,
            author_username=author.username.value,
            created_at=saved.created_at,
            likes_count=saved.likes_count,
        )
