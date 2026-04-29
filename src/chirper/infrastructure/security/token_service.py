from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from chirper.application.exceptions.application_exceptions import (
    InvalidTokenError,
    TokenExpiredError,
)
from chirper.application.ports.token_service import AbstractTokenService, TokenPayload
from chirper.config import get_settings

logger = logging.getLogger(__name__)


class JoseTokenService(AbstractTokenService):
    """Infrastructure implementation — JWT using python-jose."""

    def __init__(self) -> None:
        settings = get_settings()
        self._secret = settings.jwt_secret_key
        self._algorithm = settings.jwt_algorithm
        self._expire_minutes = settings.jwt_access_token_expire_minutes

    def create_access_token(self, payload: TokenPayload) -> str:
        expire = datetime.now(timezone.utc) + timedelta(minutes=self._expire_minutes)
        data = {
            "sub": payload.sub,
            "username": payload.username,
            "exp": expire,
        }
        token: str = jwt.encode(data, self._secret, algorithm=self._algorithm)
        return token

    def decode_access_token(self, token: str) -> TokenPayload:
        try:
            data = jwt.decode(token, self._secret, algorithms=[self._algorithm])
        except JWTError as exc:
            msg = str(exc)
            if "expired" in msg.lower():
                raise TokenExpiredError() from exc
            raise InvalidTokenError() from exc

        sub: str | None = data.get("sub")
        username: str | None = data.get("username")
        if not sub or not username:
            raise InvalidTokenError()

        return TokenPayload(sub=sub, username=username)
