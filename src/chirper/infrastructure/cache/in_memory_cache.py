from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any, Generic, TypeVar, cast

from chirper.application.ports.cache import AbstractCache, CacheKey

T = TypeVar("T")


class _CacheEntry(Generic[T]):
    """Internal cache entry with TTL support."""

    def __init__(self, value: T, expires_at: datetime | None = None) -> None:
        self.value = value
        self.expires_at = expires_at

    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return datetime.now(timezone.utc) > self.expires_at


class InMemoryCache(AbstractCache[T]):
    """
    L1 Cache — In-memory store using Python dict.
    Fast, process-local, no serialization required.
    """

    def __init__(self) -> None:
        self._store: dict[str, _CacheEntry[Any]] = {}
        self._lock = asyncio.Lock()

    async def get(self, key: CacheKey) -> T | None:
        """Get value from memory, return None if expired or missing."""
        key_str = str(key)
        async with self._lock:
            entry = self._store.get(key_str)
            if entry is None:
                return None
            if entry.is_expired():
                del self._store[key_str]
                return None
            return cast(T, entry.value)

    async def set(
        self, key: CacheKey, value: T, ttl_seconds: int | None = None
    ) -> None:
        """Set value with optional TTL."""
        key_str = str(key)
        expires_at = None
        if ttl_seconds is not None:
            expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)

        async with self._lock:
            self._store[key_str] = _CacheEntry(value, expires_at)

    async def delete(self, key: CacheKey) -> None:
        """Delete a key from memory."""
        key_str = str(key)
        async with self._lock:
            self._store.pop(key_str, None)

    async def delete_pattern(self, pattern: str) -> None:
        """Delete keys matching pattern (e.g., 'users:*')."""
        async with self._lock:
            keys_to_delete = [
                k for k in self._store if k.startswith(pattern.replace("*", ""))
            ]
            for k in keys_to_delete:
                del self._store[k]

    async def exists(self, key: CacheKey) -> bool:
        """Check if key exists and is not expired."""
        value = await self.get(key)
        return value is not None

    async def clear(self) -> None:
        """Clear all entries from memory."""
        async with self._lock:
            self._store.clear()

    async def size(self) -> int:
        """Return current number of entries (for monitoring)."""
        async with self._lock:
            return len(self._store)
