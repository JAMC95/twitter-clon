from __future__ import annotations

import logging
from dataclasses import dataclass

from chirper.application.dtos.results import TokenResult
from chirper.application.exceptions.application_exceptions import AuthenticationError
from chirper.application.ports.password_hasher import AbstractPasswordHasher
from chirper.application.ports.token_service import AbstractTokenService, TokenPayload
from chirper.domain.repositories.user_repository import AbstractUserRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LoginUserCommand:
    email: str
    password: str


class LoginUser:
    """Use case — authenticate a user and return a JWT access token."""

    def __init__(
        self,
        user_repo: AbstractUserRepository,
        password_hasher: AbstractPasswordHasher,
        token_service: AbstractTokenService,
    ) -> None:
        self._user_repo = user_repo
        self._password_hasher = password_hasher
        self._token_service = token_service

    async def execute(self, command: LoginUserCommand) -> TokenResult:
        user = await self._user_repo.find_by_email(command.email)
        if user is None:
            raise AuthenticationError()

        if not self._password_hasher.verify(
            command.password, user.hashed_password.value
        ):
            raise AuthenticationError()

        if not user.is_active:
            raise AuthenticationError()

        payload = TokenPayload(sub=str(user.id), username=user.username.value)
        token = self._token_service.create_access_token(payload)
        logger.info("User logged in: %s", user.username.value)
        return TokenResult(access_token=token)
