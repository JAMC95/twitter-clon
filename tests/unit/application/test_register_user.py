from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from chirper.application.auth.register_user import RegisterUser, RegisterUserCommand
from chirper.application.dtos.results import UserResult
from chirper.domain.exceptions.domain_exceptions import (
    DuplicateEmailError,
    DuplicateUsernameError,
)


@pytest.fixture
def user_repo() -> AsyncMock:
    repo = AsyncMock()
    repo.exists_by_email.return_value = False
    repo.exists_by_username.return_value = False
    return repo


@pytest.fixture
def password_hasher() -> MagicMock:
    hasher = MagicMock()
    hasher.hash.return_value = "$2b$12$hashed"
    return hasher


@pytest.fixture
def use_case(user_repo: AsyncMock, password_hasher: MagicMock) -> RegisterUser:
    return RegisterUser(user_repo, password_hasher)


class TestRegisterUser:
    @pytest.mark.asyncio
    async def test_successful_registration_returns_user_result(
        self, use_case: RegisterUser, user_repo: AsyncMock, password_hasher: MagicMock
    ) -> None:
        from chirper.domain.entities.user import User
        from chirper.domain.value_objects.email import Email
        from chirper.domain.value_objects.password import HashedPassword
        from chirper.domain.value_objects.username import Username

        expected_user = User(
            username=Username("alice"),
            email=Email("alice@example.com"),
            hashed_password=HashedPassword("$2b$12$hashed"),
        )
        user_repo.save.return_value = expected_user
        command = RegisterUserCommand(
            username="alice", email="alice@example.com", password="Secret123"
        )

        result = await use_case.execute(command)

        assert isinstance(result, UserResult)
        assert result.username == "alice"
        assert result.email == "alice@example.com"

    @pytest.mark.asyncio
    async def test_duplicate_email_raises_error(
        self, use_case: RegisterUser, user_repo: AsyncMock
    ) -> None:
        user_repo.exists_by_email.return_value = True
        command = RegisterUserCommand(
            username="bob", email="taken@example.com", password="Secret123"
        )

        with pytest.raises(DuplicateEmailError):
            await use_case.execute(command)

    @pytest.mark.asyncio
    async def test_duplicate_username_raises_error(
        self, use_case: RegisterUser, user_repo: AsyncMock
    ) -> None:
        user_repo.exists_by_username.return_value = True
        command = RegisterUserCommand(
            username="taken", email="new@example.com", password="Secret123"
        )

        with pytest.raises(DuplicateUsernameError):
            await use_case.execute(command)
