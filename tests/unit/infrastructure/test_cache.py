from __future__ import annotations

import pytest

from chirper.application.ports.cache import CacheKey
from chirper.infrastructure.cache import InMemoryCache, MultiLevelCacheStrategy


class TestInMemoryCache:
    """Test suite for InMemoryCache."""

    @pytest.fixture
    def cache(self) -> InMemoryCache:
        return InMemoryCache()

    @pytest.mark.asyncio
    async def test_set_and_get_value(self, cache: InMemoryCache) -> None:
        """Test basic set and get operations."""
        # Arrange
        key = CacheKey("users", "1")
        value = {"id": "1", "username": "john"}

        # Act
        await cache.set(key, value)
        result = await cache.get(key)

        # Assert
        assert result == value

    @pytest.mark.asyncio
    async def test_get_nonexistent_key_returns_none(self, cache: InMemoryCache) -> None:
        """Test that getting nonexistent key returns None."""
        # Arrange
        key = CacheKey("users", "999")

        # Act
        result = await cache.get(key)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_delete_removes_value(self, cache: InMemoryCache) -> None:
        """Test that delete removes value from cache."""
        # Arrange
        key = CacheKey("users", "1")
        await cache.set(key, {"id": "1"})

        # Act
        await cache.delete(key)
        result = await cache.get(key)

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_delete_pattern_removes_matching_keys(
        self, cache: InMemoryCache
    ) -> None:
        """Test that delete_pattern removes all matching keys."""
        # Arrange
        key1 = CacheKey("users", "1")
        key2 = CacheKey("users", "2")
        key3 = CacheKey("tweets", "1")
        await cache.set(key1, {"id": "1"})
        await cache.set(key2, {"id": "2"})
        await cache.set(key3, {"id": "1"})

        # Act
        await cache.delete_pattern("users:")

        # Assert
        assert await cache.get(key1) is None
        assert await cache.get(key2) is None
        assert await cache.get(key3) is not None

    @pytest.mark.asyncio
    async def test_exists_returns_true_for_existing_key(
        self, cache: InMemoryCache
    ) -> None:
        """Test that exists returns True for existing key."""
        # Arrange
        key = CacheKey("users", "1")
        await cache.set(key, {"id": "1"})

        # Act
        result = await cache.exists(key)

        # Assert
        assert result is True

    @pytest.mark.asyncio
    async def test_exists_returns_false_for_missing_key(
        self, cache: InMemoryCache
    ) -> None:
        """Test that exists returns False for missing key."""
        # Arrange
        key = CacheKey("users", "999")

        # Act
        result = await cache.exists(key)

        # Assert
        assert result is False

    @pytest.mark.asyncio
    async def test_clear_removes_all_entries(self, cache: InMemoryCache) -> None:
        """Test that clear removes all entries."""
        # Arrange
        await cache.set(CacheKey("users", "1"), {"id": "1"})
        await cache.set(CacheKey("users", "2"), {"id": "2"})

        # Act
        await cache.clear()

        # Assert
        assert await cache.size() == 0

    @pytest.mark.asyncio
    async def test_size_returns_correct_count(self, cache: InMemoryCache) -> None:
        """Test that size returns correct entry count."""
        # Arrange & Act
        assert await cache.size() == 0
        await cache.set(CacheKey("users", "1"), {"id": "1"})
        assert await cache.size() == 1
        await cache.set(CacheKey("users", "2"), {"id": "2"})
        assert await cache.size() == 2


class TestMultiLevelCacheStrategy:
    """Test suite for MultiLevelCacheStrategy."""

    @pytest.fixture
    def caches(
        self,
    ) -> tuple[InMemoryCache, InMemoryCache]:
        return InMemoryCache(), InMemoryCache()

    @pytest.fixture
    def strategy(
        self, caches: tuple[InMemoryCache, InMemoryCache]
    ) -> MultiLevelCacheStrategy:
        l1, l2 = caches
        return MultiLevelCacheStrategy(l1, l2, default_ttl_seconds=300)

    @pytest.mark.asyncio
    async def test_get_or_fetch_returns_from_l1(
        self, strategy: MultiLevelCacheStrategy
    ) -> None:
        """Test that get_or_fetch returns value from L1 cache."""
        # Arrange
        key = CacheKey("users", "1")
        value = {"id": "1", "username": "john"}
        await strategy._l1.set(key, value)
        fetcher_called = False

        async def fetcher() -> dict:
            nonlocal fetcher_called
            fetcher_called = True
            return {"id": "1", "username": "db_user"}

        # Act
        result = await strategy.get_or_fetch(key, fetcher)

        # Assert
        assert result == value
        assert not fetcher_called

    @pytest.mark.asyncio
    async def test_get_or_fetch_returns_from_l2_and_populates_l1(
        self, strategy: MultiLevelCacheStrategy
    ) -> None:
        """Test that get_or_fetch returns from L2 and populates L1."""
        # Arrange
        key = CacheKey("users", "1")
        l2_value = {"id": "1", "username": "jane"}
        await strategy._l2.set(key, l2_value)
        fetcher_called = False

        async def fetcher() -> dict:
            nonlocal fetcher_called
            fetcher_called = True
            return {"id": "1", "username": "db_user"}

        # Act
        result = await strategy.get_or_fetch(key, fetcher)

        # Assert
        assert result == l2_value
        assert not fetcher_called
        # Verify L1 was populated
        l1_value = await strategy._l1.get(key)
        assert l1_value == l2_value

    @pytest.mark.asyncio
    async def test_get_or_fetch_fetches_from_db_when_caches_empty(
        self, strategy: MultiLevelCacheStrategy
    ) -> None:
        """Test that get_or_fetch calls fetcher when caches empty."""
        # Arrange
        key = CacheKey("users", "1")
        db_value = {"id": "1", "username": "db_user"}

        async def fetcher() -> dict:
            return db_value

        # Act
        result = await strategy.get_or_fetch(key, fetcher)

        # Assert
        assert result == db_value
        # Verify both caches were populated
        assert await strategy._l1.get(key) == db_value
        assert await strategy._l2.get(key) == db_value

    @pytest.mark.asyncio
    async def test_invalidate_removes_from_all_levels(
        self, strategy: MultiLevelCacheStrategy
    ) -> None:
        """Test that invalidate removes from all cache levels."""
        # Arrange
        key = CacheKey("users", "1")
        value = {"id": "1"}
        await strategy._l1.set(key, value)
        await strategy._l2.set(key, value)

        # Act
        await strategy.invalidate(key)

        # Assert
        assert await strategy._l1.get(key) is None
        assert await strategy._l2.get(key) is None

    @pytest.mark.asyncio
    async def test_invalidate_pattern_removes_matching_keys(
        self, strategy: MultiLevelCacheStrategy
    ) -> None:
        """Test that invalidate_pattern removes matching keys from all levels."""
        # Arrange
        key1 = CacheKey("users", "1")
        key2 = CacheKey("users", "2")
        key3 = CacheKey("tweets", "1")
        await strategy._l1.set(key1, {"id": "1"})
        await strategy._l1.set(key2, {"id": "2"})
        await strategy._l1.set(key3, {"id": "1"})
        await strategy._l2.set(key1, {"id": "1"})
        await strategy._l2.set(key2, {"id": "2"})
        await strategy._l2.set(key3, {"id": "1"})

        # Act
        await strategy.invalidate_pattern("users:*")

        # Assert
        assert await strategy._l1.get(key1) is None
        assert await strategy._l1.get(key2) is None
        assert await strategy._l1.get(key3) is not None
        assert await strategy._l2.get(key1) is None
        assert await strategy._l2.get(key2) is None
        assert await strategy._l2.get(key3) is not None

class TestCachedRepository:
    """Test suite for CachedRepository wrapper."""

    @pytest.fixture
    def caches(self) -> tuple[InMemoryCache, InMemoryCache]:
        return InMemoryCache(), InMemoryCache()

    @pytest.fixture
    def strategy(
        self, caches: tuple[InMemoryCache, InMemoryCache]
    ) -> MultiLevelCacheStrategy:
        l1, l2 = caches
        return MultiLevelCacheStrategy(l1, l2, default_ttl_seconds=300)

    @pytest.fixture
    def mock_repository(self) -> object:
        """Simple mock repository for testing."""

        class MockRepository:
            async def find_by_id(self, user_id: str) -> dict | None:
                if user_id == "1":
                    return {"id": "1", "username": "john"}
                return None

        return MockRepository()

    @pytest.mark.asyncio
    async def test_cached_get_populates_cache_on_miss(
        self,
        strategy: MultiLevelCacheStrategy,
        mock_repository: object,
    ) -> None:
        """Test that cached_get populates cache on first fetch."""
        from chirper.infrastructure.cache import CachedRepository

        # Arrange
        wrapper = CachedRepository(mock_repository, strategy, "users")

        # Act
        result = await wrapper.cached_get("1", mock_repository.find_by_id)  # type: ignore[arg-type]

        # Assert
        assert result == {"id": "1", "username": "john"}
        assert await strategy._l1.exists(CacheKey("users", "1"))
        assert await strategy._l2.exists(CacheKey("users", "1"))

    @pytest.mark.asyncio
    async def test_cached_get_returns_none_for_missing(
        self, strategy: MultiLevelCacheStrategy, mock_repository: object
    ) -> None:
        """Test that cached_get returns None for missing entities."""
        from chirper.infrastructure.cache import CachedRepository

        # Arrange
        wrapper = CachedRepository(mock_repository, strategy, "users")

        # Act
        result = await wrapper.cached_get("999", mock_repository.find_by_id)  # type: ignore[arg-type]

        # Assert
        assert result is None

    @pytest.mark.asyncio
    async def test_invalidate_on_write_removes_cache(
        self, strategy: MultiLevelCacheStrategy, mock_repository: object
    ) -> None:
        """Test that invalidate_on_write clears cache for key."""
        from chirper.infrastructure.cache import CachedRepository

        # Arrange
        wrapper = CachedRepository(mock_repository, strategy, "users")
        key = CacheKey("users", "1")
        await strategy.warm_cache(key, {"id": "1", "username": "john"})

        # Act
        await wrapper.invalidate_on_write("1")

        # Assert
        assert not await strategy._l1.exists(key)
        assert not await strategy._l2.exists(key)

    @pytest.mark.asyncio
    async def test_invalidate_all_pattern_clears_matching_keys(
        self, strategy: MultiLevelCacheStrategy, mock_repository: object
    ) -> None:
        """Test that invalidate_all_pattern clears all matching keys."""
        from chirper.infrastructure.cache import CachedRepository

        # Arrange
        wrapper = CachedRepository(mock_repository, strategy, "users")
        key1 = CacheKey("users", "1")
        key2 = CacheKey("users", "2")
        await strategy.warm_cache(key1, {"id": "1"})
        await strategy.warm_cache(key2, {"id": "2"})

        # Act
        await wrapper.invalidate_all_pattern()

        # Assert
        assert not await strategy._l1.exists(key1)
        assert not await strategy._l1.exists(key2)
        assert not await strategy._l2.exists(key1)
        assert not await strategy._l2.exists(key2)


class TestCacheKeyFromParams:
    """Test suite for cache_key_from_params utility."""

    def test_cache_key_from_params_single_param(self) -> None:
        """Test cache key generation with single parameter."""
        from chirper.infrastructure.cache import cache_key_from_params

        # Act
        key = cache_key_from_params("users", username="john")

        # Assert
        assert key.namespace == "users"
        assert "username=john" in key.key

    def test_cache_key_from_params_multiple_params(self) -> None:
        """Test cache key generation with multiple parameters."""
        from chirper.infrastructure.cache import cache_key_from_params

        # Act
        key = cache_key_from_params("tweets", user_id="1", page="2")

        # Assert
        assert key.namespace == "tweets"
        assert "page=2" in key.key
        assert "user_id=1" in key.key

    def test_cache_key_consistent_ordering(self) -> None:
        """Test that parameter order doesn't affect key."""
        from chirper.infrastructure.cache import cache_key_from_params

        # Act
        key1 = cache_key_from_params("tweets", user_id="1", page="2")
        key2 = cache_key_from_params("tweets", page="2", user_id="1")

        # Assert
        assert str(key1) == str(key2)
