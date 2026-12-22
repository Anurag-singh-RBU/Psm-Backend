from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from api.models.outbox_message import OutboxMessage


class OutboxMessageRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, message: OutboxMessage) -> None:
        self.db.add(message)

    async def get_pending_messages(
        self, limit: int = 50, stale_locked_before: datetime | None = None
    ) -> list[OutboxMessage]:
        conditions = [
            OutboxMessage.processed_at.is_(None),
            OutboxMessage.available_at < func.now(),
        ]

        if stale_locked_before is None:
            conditions.append(OutboxMessage.locked_at.is_(None))
        else:
            conditions.append(
                or_(
                    OutboxMessage.locked_at.is_(None),
                    OutboxMessage.locked_at < stale_locked_before,
                )
            )

        statement = (
            select(OutboxMessage)
            .where(*conditions)
            .order_by(
                OutboxMessage.available_at,
                OutboxMessage.created_at,
            )
            .limit(limit)
            .with_for_update(skip_locked=True)
        )

        result = await self.db.scalars(statement)
        messages = list(result.all())

        for message in messages:
            message.locked_at = datetime.now(message.created_at.tzinfo)

        return messages

    async def mark_as_processed(self, message_id: UUID) -> bool:
        statement = (
            update(OutboxMessage)
            .where(
                OutboxMessage.id == message_id,
                OutboxMessage.processed_at.is_(None),
            )
            .values(
                processed_at=func.now(),
                locked_at=None,
                last_error=None,
            )
            .returning(OutboxMessage.id)
        )

        return await self.db.scalar(statement) is not None

    async def renew_lock(self, message_id: UUID) -> bool:
        statement = (
            update(OutboxMessage)
            .where(
                OutboxMessage.id == message_id,
                OutboxMessage.processed_at.is_(None),
            )
            .values(locked_at=func.now())
            .returning(OutboxMessage.id)
        )

        return await self.db.scalar(statement) is not None

    async def mark_as_failed(self, message_id: UUID, error: str, retry_at: datetime) -> bool:
        statement = (
            update(OutboxMessage)
            .where(
                OutboxMessage.id == message_id,
                OutboxMessage.processed_at.is_(None),
            )
            .values(
                attempt_count=OutboxMessage.attempt_count + 1,
                last_error=error,
                available_at=retry_at,
                locked_at=None,
            )
            .returning(OutboxMessage.id)
        )

        return await self.db.scalar(statement) is not None

    async def delete(self, message_id: UUID) -> bool:
        statement = (
            delete(OutboxMessage).where(OutboxMessage.id == message_id).returning(OutboxMessage.id)
        )

        return await self.db.scalar(statement) is not None
