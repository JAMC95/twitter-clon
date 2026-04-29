from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator
from typing import Any

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from chirper.config import get_settings
from chirper.infrastructure.database.connection import Base
from chirper.main import create_app

# ── Test database engine ────────────────────────────────────────────────────────

TEST_DATABASE_URL = (
    "postgresql+asyncpg://chirper:chirper_pass@localhost:5432/chirper_test"
)

_test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestAsyncSession: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=_test_engine, expire_on_commit=False, autoflush=False
)


# ── Session-scoped fixtures ────────────────────────────────────────────────────

@pytest_asyncio.fixture(scope="session")
async def create_tables() -> AsyncGenerator[None, None]:
    """Create all tables once per integration test session, drop at teardown.
    Only used when explicitly requested by integration tests.
    """
    async with _test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with _test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Yields a fresh transaction-scoped session, rolled back after each test."""
    async with _test_engine.connect() as conn:
        await conn.begin()
        async with AsyncSession(bind=conn, expire_on_commit=False) as session:
            yield session
        await conn.rollback()


# ── HTTP client fixture ────────────────────────────────────────────────────────

@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """AsyncClient bound to the test app with overridden DB dependency."""
    from chirper.infrastructure.database.connection import get_db_session
    from chirper.infrastructure.database.repositories.user_repository import SQLAlchemyUserRepository
    from chirper.infrastructure.database.repositories.tweet_repository import SQLAlchemyTweetRepository
    from chirper.infrastructure.database.repositories.follow_repository import SQLAlchemyFollowRepository

    app = create_app()

    def override_session() -> AsyncGenerator[AsyncSession, None]:
        async def _gen():
            yield db_session
        return _gen()

    app.dependency_overrides[get_db_session] = lambda: override_session()

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
