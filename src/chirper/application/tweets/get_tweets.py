from __future__ import annotations

import logging
from dataclasses import dataclass
from uuid import UUID

from chirper.application.dtos.results import TweetResult
from chirper.domain.repositories.tweet_repository import AbstractTweetRepository
from chirper.domain.repositories.user_repository import AbstractUserRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class GetGlobalTweetsCommand:
    limit: int = 20
    offset: int = 0


@dataclass(frozen=True)
class GetUserTweetsCommand:
    username: str
    limit: int = 20
    offset: int = 0


class GetGlobalTweets:
    """Use case — list the most recent tweets across all users."""

    def __init__(
        self,
        tweet_repo: AbstractTweetRepository,
        user_repo: AbstractUserRepository,
    ) -> None:
        self._tweet_repo = tweet_repo
        self._user_repo = user_repo

    async def execute(self, command: GetGlobalTweetsCommand) -> list[TweetResult]:
        tweets = await self._tweet_repo.find_global(
            limit=command.limit, offset=command.offset
        )
        results: list[TweetResult] = []
        for tweet in tweets:
            author = await self._user_repo.find_by_id(tweet.author_id)
            username = author.username.value if author else "unknown"
            results.append(
                TweetResult(
                    id=tweet.id,
                    content=tweet.content.value,
                    author_id=tweet.author_id,
                    author_username=username,
                    created_at=tweet.created_at,
                    likes_count=tweet.likes_count,
                )
            )
        return results
