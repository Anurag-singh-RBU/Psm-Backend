from uuid import UUID

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.password_reset_token import PasswordResetToken


class PasswordResetTokenRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_token_hash(self, token_hash: str) -> PasswordResetToken | None:
        statement = select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash)

        return await self.db.scalar(statement)

    async def create(self, token: PasswordResetToken) -> PasswordResetToken:
        self.db.add(token)

        return token

    async def mark_as_consumed(self, token_hash: str) -> bool:
        statement = (
            update(PasswordResetToken)
            .where(
                PasswordResetToken.token_hash == token_hash,
                PasswordResetToken.consumed_at.is_(None),
                PasswordResetToken.expires_at > func.now(),
            )
            .values(consumed_at=func.now())
            .returning(PasswordResetToken.id)
        )

        return await self.db.scalar(statement) is not None

    async def delete_by_user_id(self, user_id: UUID) -> bool:
        statement = (
            delete(PasswordResetToken)
            .where(PasswordResetToken.user_id == user_id)
            .returning(PasswordResetToken.id)
        )

        return await self.db.scalar(statement) is not None
