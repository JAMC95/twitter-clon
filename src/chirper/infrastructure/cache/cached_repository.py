from __future__ import annotations

import logging
from collections.abc import Awaitable
from typing import Any, Callable, TypeVar, cast

from chirper.application.ports.cache import AbstractCacheStrategy, CacheKey

T = TypeVar("T")

logger = logging.getLogger(__name__)


class CachedRepository:
    """
    Wrapper to add caching to repository methods.
    Handles cache invalidation on write operations.
    """

    def __init__(
        self,
        repository: Any,
        cache_strategy: AbstractCacheStrategy,
        entity_namespace: str,
    ) -> None:
        self._repo = repository
        self._cache = cache_strategy
        self._namespace = entity_namespace

    def _cache_key(self, identifier: str) -> CacheKey:
        """Generate cache key for entity."""
        return CacheKey(self._namespace, identifier)

    async def cached_get(
        self,
        identifier: str,
        getter: Callable[[str], Awaitable[T | None]],
    ) -> T | None:
        """
        Get with automatic caching.
        getter is the original repository method (e.g., find_by_id).
        """
        key = self._cache_key(identifier)

        async def fetcher() -> Any:
            value = await getter(identifier)
            if value is None:
                raise ValueError(f"Not found: {identifier}")
            return value

        try:
            # If not in cache, fetch from DB and populate cache
            result = await self._cache.get_or_fetch(key, fetcher)
            return cast(T, result)
        except ValueError:
            # Not found in DB
            return None

    async def invalidate_on_write(self, identifier: str) -> None:
        """Invalidate cache after write/delete operation."""
        key = self._cache_key(identifier)
        await self._cache.invalidate(key)
        logger.debug(f"Invalidated cache for {self._namespace}:{identifier}")

    async def invalidate_all_pattern(self, pattern: str = "*") -> None:
        """Invalidate all entries matching pattern."""
        full_pattern = f"{self._namespace}:{pattern}"
        await self._cache.invalidate_pattern(full_pattern)
        logger.debug(f"Invalidated cache pattern: {full_pattern}")


def cache_key_from_params(namespace: str, **params: Any) -> CacheKey:
    """
    Generate cache key from multiple parameters.
    Useful for queries with parameters (e.g., find by username).
    """
    param_str = "|".join(f"{k}={v}" for k, v in sorted(params.items()))
    return CacheKey(namespace, param_str)
