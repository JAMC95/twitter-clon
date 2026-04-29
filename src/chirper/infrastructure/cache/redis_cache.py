from __future__ import annotations

import json
import logging
from typing import Any, TypeVar, cast

import redis.asyncio as redis

from chirper.application.ports.cache import AbstractCache, CacheKey

logger = logging.getLogger(__name__)
T = TypeVar("T")


class RedisCache(AbstractCache[T]):
    """
    L2 Cache — Distributed store for multi-process/multi-server scenarios.
    Serializes values as JSON for inter-process communication.
    """

    def __init__(self, redis_url: str = "redis://localhost:6379/0") -> None:
        self._redis_url = redis_url
        self._client: Any = None

    async def _ensure_connected(self) -> Any:
        """Lazy connection to Redis."""
        if self._client is None:
            self._client = await redis.from_url(self._redis_url)  # type: ignore[no-untyped-call]
        return self._client

    async def get(self, key: CacheKey) -> T | None:
        """Get value from Redis, return None if not found."""
        try:
            client = await self._ensure_connected()
            key_str = str(key)
            value = await client.get(key_str)
            if value is None:
                return None
            result = json.loads(value)
            return cast(T, result)
        except Exception:
            # Gracefully degrade on Redis failures
            return None

    async def set(
        self, key: CacheKey, value: T, ttl_seconds: int | None = None
    ) -> None:
        """Set value in Redis with optional TTL."""
        try:
            client = await self._ensure_connected()
            key_str = str(key)
            serialized = json.dumps(value, default=str)
            if ttl_seconds is not None:
                await client.setex(key_str, ttl_seconds, serialized)
            else:
                await client.set(key_str, serialized)
        except Exception as e:
            logger.debug(f"Redis set failed: {e}")

    async def delete(self, key: CacheKey) -> None:
        """Delete a key from Redis."""
        try:
            client = await self._ensure_connected()
            key_str = str(key)
            await client.delete(key_str)
        except Exception as e:
            logger.debug(f"Redis delete failed: {e}")

    async def delete_pattern(self, pattern: str) -> None:
        """Delete keys matching pattern."""
        try:
            client = await self._ensure_connected()
            # pattern is like "users:*"
            cursor = 0
            while True:
                cursor, keys = await client.scan(cursor, match=pattern, count=100)
                if keys:
                    await client.delete(*keys)
                if cursor == 0:
                    break
        except Exception as e:
            logger.debug(f"Redis delete_pattern failed: {e}")

    async def exists(self, key: CacheKey) -> bool:
        """Check if key exists in Redis."""
        try:
            client = await self._ensure_connected()
            key_str = str(key)
            result = await client.exists(key_str)
            return cast(bool, result > 0)
        except Exception:
            return False

    async def clear(self) -> None:
        """Clear all entries from Redis."""
        try:
            client = await self._ensure_connected()
            await client.flushdb()
        except Exception as e:
            logger.debug(f"Redis clear failed: {e}")

    async def close(self) -> None:
        """Close Redis connection."""
        if self._client is not None:
            await self._client.close()
