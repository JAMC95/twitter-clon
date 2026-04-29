from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from chirper.application.tweets.create_tweet import CreateTweet, CreateTweetCommand
from chirper.domain.entities.tweet import Tweet
from chirper.domain.entities.user import User
from chirper.domain.exceptions.domain_exceptions import (
    InvalidTweetContentError,
    UserNotFoundError,
)
from chirper.domain.value_objects.email import Email
from chirper.domain.value_objects.password import HashedPassword
from chirper.domain.value_objects.tweet_content import TweetContent
from chirper.domain.value_objects.username import Username


@pytest.fixture
def author() -> User:
    return User(
        username=Username("alice"),
        email=Email("alice@example.com"),
        hashed_password=HashedPassword("hashed"),
    )


@pytest.fixture
def tweet_repo() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def user_repo(author: User) -> AsyncMock:
    repo = AsyncMock()
    repo.find_by_id.return_value = author
    return repo


@pytest.fixture
def use_case(tweet_repo: AsyncMock, user_repo: AsyncMock) -> CreateTweet:
    return CreateTweet(tweet_repo, user_repo)


class TestCreateTweet:
    @pytest.mark.asyncio
    async def test_valid_tweet_is_saved(
        self, use_case: CreateTweet, tweet_repo: AsyncMock, author: User
    ) -> None:
        saved_tweet = Tweet(author_id=author.id, content=TweetContent("Hello Chirper!"))
        tweet_repo.save.return_value = saved_tweet
        command = CreateTweetCommand(author_id=author.id, content="Hello Chirper!")

        result = await use_case.execute(command)

        assert result.content == "Hello Chirper!"
        assert result.author_username == "alice"
        tweet_repo.save.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_empty_content_raises_error(
        self, use_case: CreateTweet
    ) -> None:
        command = CreateTweetCommand(author_id=uuid4(), content="")

        with pytest.raises(InvalidTweetContentError):
            await use_case.execute(command)

    @pytest.mark.asyncio
    async def test_unknown_author_raises_error(
        self, use_case: CreateTweet, user_repo: AsyncMock
    ) -> None:
        user_repo.find_by_id.return_value = None
        command = CreateTweetCommand(author_id=uuid4(), content="Valid content")

        with pytest.raises(UserNotFoundError):
            await use_case.execute(command)

    @pytest.mark.asyncio
    async def test_content_over_280_chars_raises_error(
        self, use_case: CreateTweet
    ) -> None:
        command = CreateTweetCommand(author_id=uuid4(), content="x" * 281)

        with pytest.raises(InvalidTweetContentError):
            await use_case.execute(command)
