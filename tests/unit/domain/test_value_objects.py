from __future__ import annotations

import pytest

from chirper.domain.exceptions.domain_exceptions import (
    InvalidEmailError,
    InvalidTweetContentError,
    InvalidUsernameError,
)
from chirper.domain.value_objects.email import Email
from chirper.domain.value_objects.tweet_content import TweetContent
from chirper.domain.value_objects.username import Username


class TestEmail:
    def test_valid_email_is_accepted(self) -> None:
        email = Email("user@example.com")

        assert email.value == "user@example.com"

    def test_invalid_email_raises_error(self) -> None:
        with pytest.raises(InvalidEmailError):
            Email("not-an-email")

    def test_email_without_domain_raises_error(self) -> None:
        with pytest.raises(InvalidEmailError):
            Email("user@")

    def test_str_returns_value(self) -> None:
        email = Email("hello@world.io")

        assert str(email) == "hello@world.io"


class TestUsername:
    def test_valid_username_is_accepted(self) -> None:
        username = Username("john_doe")

        assert username.value == "john_doe"

    def test_too_short_raises_error(self) -> None:
        with pytest.raises(InvalidUsernameError):
            Username("ab")

    def test_too_long_raises_error(self) -> None:
        with pytest.raises(InvalidUsernameError):
            Username("a" * 31)

    def test_special_chars_raise_error(self) -> None:
        with pytest.raises(InvalidUsernameError):
            Username("bad-name!")


class TestTweetContent:
    def test_valid_content_is_accepted(self) -> None:
        content = TweetContent("Hello world!")

        assert content.value == "Hello world!"

    def test_empty_content_raises_error(self) -> None:
        with pytest.raises(InvalidTweetContentError):
            TweetContent("")

    def test_whitespace_only_raises_error(self) -> None:
        with pytest.raises(InvalidTweetContentError):
            TweetContent("   ")

    def test_content_over_280_chars_raises_error(self) -> None:
        with pytest.raises(InvalidTweetContentError):
            TweetContent("x" * 281)

    def test_content_is_stripped(self) -> None:
        content = TweetContent("  hello  ")

        assert content.value == "hello"

    def test_len_returns_character_count(self) -> None:
        content = TweetContent("hi")

        assert len(content) == 2
