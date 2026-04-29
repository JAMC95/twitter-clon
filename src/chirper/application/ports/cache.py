from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any, Generic, TypeVar

T = TypeVar("T")


class CacheError(Exception):
    """Base exception for cache operations."""


class CacheKey:
    """Type-safe cache key representation."""

    def __init__(self, namespace: str, key: str) -> None:
        self.namespace = namespace
        self.key = key

    def __str__(self) -> str:
        return f"{self.namespace}:{self.key}"

    def __repr__(self) -> str:
        return f"CacheKey({self.namespace}:{self.key})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CacheKey):
            return False
        return self.namespace == other.namespace and self.key == other.key

    def __hash__(self) -> int:
        return hash((self.namespace, self.key))


class AbstractCache(ABC, Generic[T]):
    """Abstract base class for cache implementations."""

    @abstractmethod
    async def get(self, key: CacheKey) -> T | None:
        """Get a value from cache. Returns None if not found."""

    @abstractmethod
    async def set(
        self, key: CacheKey, value: T, ttl_seconds: int | None = None
    ) -> None:
        """Set a value in cache with optional TTL."""

    @abstractmethod
    async def delete(self, key: CacheKey) -> None:
        """Delete a value from cache."""

    @abstractmethod
    async def delete_pattern(self, pattern: str) -> None:
        """Delete all keys matching a pattern (namespace:*)."""

    @abstractmethod
    async def exists(self, key: CacheKey) -> bool:
        """Check if a key exists in cache."""

    @abstractmethod
    async def clear(self) -> None:
        """Clear all cache entries."""


class AbstractCacheStrategy(ABC):
    """
    Multi-level cache strategy: memory → Redis → DB.
    Implements coherent invalidation across all levels.
    """

    @abstractmethod
    async def get_or_fetch(
        self, key: CacheKey, fetcher: Callable[[], Any]
    ) -> Any:
        """
        Try to get from cache (L1 → L2).
        If not found, call fetcher to get from DB,
        then populate both cache levels.
        """

    @abstractmethod
    async def warm_cache(self, key: CacheKey, value: Any) -> None:
        """Proactively populate cache (useful for preloading)."""

    @abstractmethod
    async def invalidate(self, key: CacheKey) -> None:
        """Invalidate key across all cache levels."""

    @abstractmethod
    async def invalidate_pattern(self, pattern: str) -> None:
        """Invalidate keys matching pattern across all levels."""
