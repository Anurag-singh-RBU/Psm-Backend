from typing import Any
from uuid import uuid4 as uuid

from api.repositories.dependencies import RedisRepositoryDep
from api.schemas.auth import SignupSession
from api.services.constants import SIGNUP_SESSION_TTL, SignupStatus


class SignupSessionService:
    def __init__(self, redis_repository: RedisRepositoryDep) -> None:
        self.redis_repository = redis_repository

    async def create_session(self, session: SignupSession) -> None:
        session_id = uuid().hex
        redis_key = f"signup:{session_id}"

        session_data = session.model_dump(mode="json", exclude_none=True)

        await self.redis_repository.hset_with_expiry(
            key=redis_key, mapping=session_data, seconds=SIGNUP_SESSION_TTL
        )

    async def get_session(self, session_id: str) -> SignupSession | None:
        redis_key = f"signup:{session_id}"

        session_data = await self.redis_repository.hgetall(redis_key)

        if not session_data:
            return None

        return SignupSession.model_validate(session_data)

    async def delete_session(self, session_id: str) -> None:
        redis_key = f"signup:{session_id}"

        await self.redis_repository.delete(redis_key)

    async def transition_status(
        self,
        session_id: str,
        expected_status: SignupStatus,
        new_status: SignupStatus,
        updates: dict[str, Any],
    ) -> bool:
        redis_key = f"signup:{session_id}"

        mapping = {**updates, "status": new_status.value}

        return await self.redis_repository.hset_if_equals(
            key=redis_key, field="status", expected_value=expected_status.value, mapping=mapping
        )
