from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.auth_session import AuthSession


class AuthSessionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_user_id(self, user_id: UUID) -> AuthSession | None:
        statement = select(AuthSession).where(AuthSession.user_id == user_id)
        return await self.db.scalar(statement)

    async def create(self, auth_session: AuthSession) -> AuthSession:
        self.db.add(auth_session)
        return auth_session

    async def delete_by_user_id(self, user_id: UUID) -> bool:
        statement = (
            delete(AuthSession).where(AuthSession.user_id == user_id).returning(AuthSession.id)
        )

        return await self.db.scalar(statement) is not None

    async def get_by_refresh_token_hash(self, refresh_token_hash: str) -> AuthSession | None:
        statement = select(AuthSession).where(AuthSession.refresh_token_hash == refresh_token_hash)

        return await self.db.scalar(statement)
