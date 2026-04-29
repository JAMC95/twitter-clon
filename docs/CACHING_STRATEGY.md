"""
Example: How to integrate multi-level caching with existing repositories.

This demonstrates how to wrap repository methods with the caching strategy
for automatic L1/L2 cache management with coherent invalidation.
"""

from __future__ import annotations

from uuid import UUID

from chirper.application.ports.cache import CacheKey
from chirper.domain.entities.user import User
from chirper.infrastructure.cache import (
    CachedRepository,
    MultiLevelCacheStrategy,
    cache_key_from_params,
)

# Example usage pattern:


class CachedUserRepositoryExample:
    """
    Example wrapper around SQLAlchemyUserRepository with multi-level caching.
    In practice, this would wrap the real repository.
    """

    def __init__(
        self,
        original_repository: object,  # AbstractUserRepository
        cache_strategy: MultiLevelCacheStrategy,
    ) -> None:
        self._repo = original_repository
        self._cache_wrapper = CachedRepository(
            original_repository, cache_strategy, "users"
        )

    async def find_by_id(self, user_id: UUID) -> User | None:
        """
        Get user by ID with caching.
        Cache key: "users:user_id"
        """
        return await self._cache_wrapper.cached_get(
            str(user_id),
            self._repo.find_by_id,
        )

    async def find_by_username(self, username: str) -> User | None:
        """
        Get user by username with caching.
        Cache key: "users:username=john"
        """
        key = cache_key_from_params("users", username=username)
        value = await self._cache_wrapper._cache.get_or_fetch(
            key,
            lambda: self._repo.find_by_username(username),
        )
        return value if value else None

    async def save(self, user: User) -> User:
        """
        Save user and invalidate related caches.
        Triggers invalidation on all user caches.
        """
        # Call original save
        result = await self._repo.save(user)

        # Invalidate caches: both by ID and by username
        await self._cache_wrapper.invalidate_on_write(str(user.id))
        username_key = cache_key_from_params("users", username=user.username.value)
        await self._cache_wrapper._cache.invalidate(username_key)

        return result

    async def delete_by_id(self, user_id: UUID) -> None:
        """
        Delete user and invalidate cache.
        """
        await self._repo.delete_by_id(user_id)
        await self._cache_wrapper.invalidate_on_write(str(user_id))


# Configuration example (in main.py or dependency setup):

"""
from chirper.infrastructure.cache import (
    InMemoryCache,
    MultiLevelCacheStrategy,
    RedisCache,
)

# Initialize caches
l1_cache = InMemoryCache()
l2_cache = RedisCache("redis://localhost:6379/0")

# Create strategy
cache_strategy = MultiLevelCacheStrategy(
    l1_cache=l1_cache,
    l2_cache=l2_cache,
    default_ttl_seconds=300,  # 5 minutes
)

# Wrap repository
user_repo_cached = CachedUserRepositoryExample(
    original_repository=sql_alchemy_user_repo,
    cache_strategy=cache_strategy,
)
"""


# Cache invalidation patterns for different scenarios:

"""
1. SINGLE KEY INVALIDATION:
   User updates their profile → invalidate the specific user cache

2. PATTERN INVALIDATION:
   User creates a tweet → invalidate user's feed cache
   Pattern: "feed:user_id:*"

3. CASCADING INVALIDATION:
   User updates username → invalidate by-username lookup + feed + timeline caches
   await cache_strategy.invalidate_pattern("users:*")
   await cache_strategy.invalidate_pattern("feed:user_id:*")

4. CACHE WARMING:
   On app startup, preload frequently accessed data
   for user_id in popular_user_ids:
       user = await original_repo.find_by_id(user_id)
       await cache_strategy.warm_cache(CacheKey("users", user_id), user)
"""
