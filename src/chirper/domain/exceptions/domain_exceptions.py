from __future__ import annotations


class DomainException(Exception):
    """Base class for all domain exceptions."""


class InvalidEmailError(DomainException):
    def __init__(self, value: str) -> None:
        super().__init__(f"Invalid email address: '{value}'")


class InvalidUsernameError(DomainException):
    def __init__(self, value: str) -> None:
        msg = (
            f"Invalid username '{value}': "
            "must be 3-30 alphanumeric characters or underscores"
        )
        super().__init__(msg)


class InvalidTweetContentError(DomainException):
    def __init__(self, reason: str) -> None:
        super().__init__(f"Invalid tweet content: {reason}")


class UserNotFoundError(DomainException):
    def __init__(self, identifier: str) -> None:
        super().__init__(f"User not found: '{identifier}'")


class TweetNotFoundError(DomainException):
    def __init__(self, tweet_id: str) -> None:
        super().__init__(f"Tweet not found: '{tweet_id}'")


class DuplicateEmailError(DomainException):
    def __init__(self, email: str) -> None:
        super().__init__(f"Email already registered: '{email}'")


class DuplicateUsernameError(DomainException):
    def __init__(self, username: str) -> None:
        super().__init__(f"Username already taken: '{username}'")


class UnauthorizedError(DomainException):
    def __init__(self, reason: str = "Unauthorized") -> None:
        super().__init__(reason)


class AlreadyFollowingError(DomainException):
    def __init__(self, target: str) -> None:
        super().__init__(f"You are already following '{target}'")


class NotFollowingError(DomainException):
    def __init__(self, target: str) -> None:
        super().__init__(f"You are not following '{target}'")
