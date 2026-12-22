from api.core.database import AsyncSessionLocal
from api.core.redis import redis_client
from api.initializers.username_bloom_filter import UsernameBloomFilterInit
from api.repositories.redis_repository import RedisRepository
from api.repositories.user_repository import UserRepository


async def initialize_username_bloom_filter() -> None:
    async with AsyncSessionLocal() as db:
        init = UsernameBloomFilterInit(
            redis_repository=RedisRepository(redis_client), user_repository=UserRepository(db)
        )

        await init.initialize()
