from uuid import UUID

from redis.exceptions import ResponseError

from api.core.constants import (
    USERNAME_BLOOM_FILTER_CAPACITY,
    USERNAME_BLOOM_FILTER_ERROR_RATE,
    USERNAME_BLOOM_FILTER_EXPANSION,
    USERNAME_BLOOM_FILTER_KEY,
)
from api.repositories.dependencies import RedisRepositoryDep, UserRepositoryDep


class UsernameBloomFilterInit:
    def __init__(
        self, redis_repository: RedisRepositoryDep, user_repository: UserRepositoryDep
    ) -> None:
        self.redis_repository = redis_repository
        self.user_repository = user_repository

    async def initialize(self) -> None:
        cursor_key = f"{USERNAME_BLOOM_FILTER_KEY}:backfill:cursor"
        complete_key = f"{USERNAME_BLOOM_FILTER_KEY}:backfill:complete"

        filter_created = True

        try:
            await self.redis_repository.bloom_reserve(
                key=USERNAME_BLOOM_FILTER_KEY,
                error_rate=USERNAME_BLOOM_FILTER_ERROR_RATE,
                capacity=USERNAME_BLOOM_FILTER_CAPACITY,
                expansion=USERNAME_BLOOM_FILTER_EXPANSION,
            )

        except ResponseError as exc:
            if "item exists" not in str(exc).lower():
                raise

            filter_created = False

        if filter_created:
            await self.redis_repository.delete(cursor_key)
            await self.redis_repository.delete(complete_key)

        if await self.redis_repository.exists(complete_key):
            return

        cursor = await self.redis_repository.get(cursor_key)
        last_user_id = UUID(cursor) if cursor else None

        while usernames := await self.user_repository.get_usernames_batch(
            last_user_id=last_user_id
        ):
            for _, username in usernames:
                await self.redis_repository.bloom_add(key=USERNAME_BLOOM_FILTER_KEY, item=username)

            last_user_id = usernames[-1][0]

            await self.redis_repository.set(key=cursor_key, value=str(last_user_id))

        await self.redis_repository.set(key=complete_key, value="1")
