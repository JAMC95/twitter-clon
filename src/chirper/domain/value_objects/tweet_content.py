from __future__ import annotations

from dataclasses import dataclass

from chirper.domain.exceptions.domain_exceptions import InvalidTweetContentError

MAX_TWEET_LENGTH = 280
MIN_TWEET_LENGTH = 1


@dataclass(frozen=True)
class TweetContent:
    """Value Object — tweet body guaranteed to be non-empty and ≤ 280 chars."""

    value: str

    def __post_init__(self) -> None:
        stripped = self.value.strip()
        if len(stripped) < MIN_TWEET_LENGTH:
            raise InvalidTweetContentError("content cannot be empty")
        if len(self.value) > MAX_TWEET_LENGTH:
            raise InvalidTweetContentError(
                f"content exceeds {MAX_TWEET_LENGTH} characters (got {len(self.value)})"
            )
        # Use object.__setattr__ because the dataclass is frozen
        object.__setattr__(self, "value", stripped)

    def __str__(self) -> str:
        return self.value

    def __len__(self) -> int:
        return len(self.value)
