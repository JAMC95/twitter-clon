from __future__ import annotations

import logging
from collections.abc import Awaitable
from typing import Any, Callable, TypeVar, cast

from chirper.application.ports.cache import (
    AbstractCache,
    AbstractCacheStrategy,
    CacheKey,
)

T = TypeVar("T")

logger = logging.getLogger(__name__)


class MultiLevelCacheStrategy(AbstractCacheStrategy):
    """
    Three-level cache strategy:
    1. L1: In-memory (fast, process-local)
    2. L2: Redis (distributed, inter-process)
    3. L3: Database (source of truth)

    Coherent invalidation: invalidate L1 → L2 → maintain DB consistency.
    """

    def __init__(
        self,
        l1_cache: AbstractCache[Any],
        l2_cache: AbstractCache[Any],
        default_ttl_seconds: int = 300,
    ) -> None:
        self._l1 = l1_cache
        self._l2 = l2_cache
        self._default_ttl = default_ttl_seconds

    async def get_or_fetch(
        self, key: CacheKey, fetcher: Callable[[], Awaitable[T]]
    ) -> T:
        """
        Try to get from cache (memory → Redis).
        If not found, call fetcher to get from DB,
        then populate both cache levels.
        """
        # Try L1 (memory)
        value = await self._l1.get(key)
        if value is not None:
            logger.debug(f"Cache hit L1: {key}")
            return cast(T, value)

        # Try L2 (Redis)
        value = await self._l2.get(key)
        if value is not None:
            logger.debug(f"Cache hit L2: {key}")
            # Populate L1 from L2
            await self._l1.set(key, value, self._default_ttl)
            return cast(T, value)

        # Miss in both caches, fetch from DB (L3)
        logger.debug(f"Cache miss, fetching from DB: {key}")
        value = await fetcher()

        # Populate both cache levels
        await self._l1.set(key, value, self._default_ttl)
        await self._l2.set(key, value, self._default_ttl)

        return value

    async def invalidate(self, key: CacheKey) -> None:
        """Invalidate key across all cache levels."""
        logger.debug(f"Invalidating cache key: {key}")
        await self._l1.delete(key)
        await self._l2.delete(key)

    async def invalidate_pattern(self, pattern: str) -> None:
        """Invalidate keys matching pattern across all levels."""
        logger.debug(f"Invalidating cache pattern: {pattern}")
        await self._l1.delete_pattern(pattern)
        await self._l2.delete_pattern(pattern)

    async def warm_cache(self, key: CacheKey, value: Any) -> None:
        """Proactively populate cache (useful for preloading)."""
        await self._l1.set(key, value, self._default_ttl)
        await self._l2.set(key, value, self._default_ttl)
