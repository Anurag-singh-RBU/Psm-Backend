from uuid import UUID

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.email_verification_token import EmailVerificationToken


class EmailVerificationTokenRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_user_id(self, user_id: UUID) -> EmailVerificationToken | None:
        statement = select(EmailVerificationToken).where(EmailVerificationToken.user_id == user_id)
        return await self.db.scalar(statement)

    async def create(self, token: EmailVerificationToken) -> EmailVerificationToken:
        self.db.add(token)
        return token

    async def increment_failed_attempts(self, user_id: UUID) -> int | None:
        statement = (
            update(EmailVerificationToken)
            .where(
                EmailVerificationToken.user_id == user_id,
                EmailVerificationToken.failed_attempts < 4,
                EmailVerificationToken.consumed_at.is_(None),
            )
            .values(failed_attempts=EmailVerificationToken.failed_attempts + 1)
            .returning(EmailVerificationToken.failed_attempts)
        )

        return await self.db.scalar(statement)

    async def mark_as_consumed(self, user_id: UUID) -> bool:
        statement = (
            update(EmailVerificationToken)
            .where(
                EmailVerificationToken.user_id == user_id,
                EmailVerificationToken.consumed_at.is_(None),
                EmailVerificationToken.expires_at > func.now(),
            )
            .values(consumed_at=func.now())
            .returning(EmailVerificationToken.id)
        )

        return await self.db.scalar(statement) is not None

    async def delete_by_user_id(self, user_id: UUID) -> bool:
        statement = (
            delete(EmailVerificationToken)
            .where(EmailVerificationToken.user_id == user_id)
            .returning(EmailVerificationToken.id)
        )

        return await self.db.scalar(statement) is not None

    async def delete_consumed_tokens(self, user_id: UUID) -> None:
        statement = (
            delete(EmailVerificationToken)
            .where(
                EmailVerificationToken.user_id == user_id,
                EmailVerificationToken.consumed_at.is_(None),
            )
            .returning(EmailVerificationToken.id)
        )

        await self.db.execute(statement)
