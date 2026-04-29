from __future__ import annotations

import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import cast

from passlib.context import CryptContext

from chirper.application.ports.password_hasher import AbstractPasswordHasher

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
_executor = ThreadPoolExecutor(max_workers=4)


class BcryptPasswordHasher(AbstractPasswordHasher):
    """Infrastructure implementation — bcrypt password hashing via passlib."""

    def hash(self, plain_password: str) -> str:
        return cast(str, _pwd_context.hash(plain_password))

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        return cast(bool, _pwd_context.verify(plain_password, hashed_password))

    async def async_hash(self, plain_password: str) -> str:
        """Non-blocking hash — run bcrypt in a thread-pool executor."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(_executor, self.hash, plain_password)

    async def async_verify(self, plain_password: str, hashed_password: str) -> bool:
        """Non-blocking verify — run bcrypt in a thread-pool executor."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            _executor, self.verify, plain_password, hashed_password
        )
