from typing import Any

from redis.asyncio import Redis


class RedisRepository:
    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    async def get(self, key: str) -> str | None:
        return await self.redis.get(key)

    async def hset_with_expiry(self, key: str, mapping: dict[str, Any], seconds: int) -> int:
        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.hset(key, mapping=mapping)
            pipe.expire(key, seconds)

            result = await pipe.execute()

        return result[0]

    async def hset_if_equals(
        self, key: str, field: str, expected_value: str, mapping: dict[str, Any]
    ) -> bool:
        script = """
        local current = redis.call("HGET", KEYS[1], ARGV[1])

        if current ~= ARGV[2] then
            return 0
        end

        for i = 3, #ARGV, 2 do
            redis.call("HSET", KEYS[1], ARGV[i], ARGV[i + 1])
        end

        return 1
        """

        args = [field, expected_value]

        for name, value in mapping.items():
            args.extend([name, value])

        result = await self.redis.eval(script, 1, key, *args)

        return bool(result)

    async def hgetall(self, key: str) -> dict[str, str]:
        return await self.redis.hgetall(key)

    async def hdel(self, key: str, *fields: str) -> int:
        return await self.redis.hdel(key, *fields)

    async def delete(self, key: str) -> int:
        return await self.redis.delete(key)

    async def ttl(self, key: str) -> int:
        return await self.redis.ttl(key)

    async def getdel(self, key: str) -> str | None:
        return await self.redis.getdel(key)

    async def increment_with_expiry(self, key: str, limit: int, seconds: int) -> tuple[int, bool]:
        script = """
        local current = tonumber(redis.call("GET", KEYS[1]) or "0")

        if current >= tonumber(ARGV[1]) then
            return {current, 0}
        end

        local count = redis.call("INCR", KEYS[1])

        if count == 1 then
            redis.call("EXPIRE", KEYS[1], ARGV[2])
        end

        return {count, 1}
        """

        result = await self.redis.eval(script, 1, key, limit, seconds)

        return int(result[0]), bool(result[1])

    async def bloom_exists(self, key: str, item: str) -> bool:
        result = await self.redis.execute_command("BF.EXISTS", key, item)

        return bool(result)

    async def bloom_add(self, key: str, item: str) -> bool:
        result = await self.redis.execute_command("BF.ADD", key, item)

        return bool(result)

    async def bloom_reserve(
        self, key: str, error_rate: float, capacity: int, expansion: int
    ) -> None:
        await self.redis.execute_command(
            "BF.RESERVE", key, error_rate, capacity, "EXPANSION", expansion
        )

    async def key_set(self, key: str, value: str) -> None:
        await self.redis.set(key, value)

    async def exists(self, key: str) -> bool:
        return bool(await self.redis.exists(key))
