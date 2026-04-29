from __future__ import annotations

import logging
from dataclasses import dataclass
from uuid import UUID

from chirper.application.exceptions.application_exceptions import PermissionDeniedError
from chirper.domain.exceptions.domain_exceptions import TweetNotFoundError
from chirper.domain.repositories.tweet_repository import AbstractTweetRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class DeleteTweetCommand:
    tweet_id: UUID
    requesting_user_id: UUID


class DeleteTweet:
    """Use case — delete a tweet (only the author may delete their own tweet)."""

    def __init__(self, tweet_repo: AbstractTweetRepository) -> None:
        self._tweet_repo = tweet_repo

    async def execute(self, command: DeleteTweetCommand) -> None:
        tweet = await self._tweet_repo.find_by_id(command.tweet_id)
        if tweet is None:
            raise TweetNotFoundError(str(command.tweet_id))

        if tweet.author_id != command.requesting_user_id:
            raise PermissionDeniedError("You can only delete your own tweets")

        await self._tweet_repo.delete(command.tweet_id)
        logger.info(
            "Tweet %s deleted by user %s", command.tweet_id, command.requesting_user_id
        )
