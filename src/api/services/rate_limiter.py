from api.repositories.dependencies import RedisRepositoryDep


class RateLimiterService:
    def __init__(self, redis_repository: RedisRepositoryDep) -> None:
        self.redis = redis_repository

    async def check_rate_limit(self, key: str, limit: int, window: int) -> bool:
        count, attempts = await self.redis.increment_with_expiry(
            key=key, limit=limit, seconds=window
        )

        return attempts

    async def get_remaining_attempts(self, key: str, limit: int) -> int:
        attempts = await self.redis.get(key)

        if attempts is None:
            return limit

        return max(0, limit - int(attempts))

    async def reset_rate_limit(self, key: str) -> bool:
        return bool(await self.redis.delete(key))

    async def get_rate_limit_count(self, key: str) -> int:
        attempts = await self.redis.get(key)

        return int(attempts or 0)

    async def get_retry_after(self, key: str) -> int:
        return await self.redis.ttl(key)
