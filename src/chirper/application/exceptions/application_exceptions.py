from __future__ import annotations


class ApplicationException(Exception):
    """Base class for all application-layer exceptions."""


class AuthenticationError(ApplicationException):
    def __init__(self) -> None:
        super().__init__("Invalid credentials")


class TokenExpiredError(ApplicationException):
    def __init__(self) -> None:
        super().__init__("Token has expired")


class InvalidTokenError(ApplicationException):
    def __init__(self) -> None:
        super().__init__("Invalid or malformed token")


class PermissionDeniedError(ApplicationException):
    def __init__(self, reason: str = "Permission denied") -> None:
        super().__init__(reason)
