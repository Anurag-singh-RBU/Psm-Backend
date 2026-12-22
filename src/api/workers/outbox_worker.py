import asyncio
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from api.dependencies.uow import UnitOfWork
from api.exceptions.outbox import OutboxEventNotSupportedError
from api.models.outbox_message import OutboxMessage
from api.repositories.outbox_messages_repository import OutboxMessageRepository
from api.repositories.redis_repository import RedisRepository
from api.repositories.user_repository import UserRepository
from api.schemas.auth import SignupEmailPayload
from api.services.constants import OutboxEventType
from api.services.email import EmailService
from api.services.signup_session import SignupSessionService
from api.workers.constants import (
    OUTBOX_LOCK_HEARTBEAT_SECONDS,
    OUTBOX_LOCK_LEASE_SECONDS,
    OUTBOX_MAX_ATTEMPTS,
    OUTBOX_RETRY_BASE_SECONDS,
    OUTBOX_RETRY_MAX_SECONDS,
)
from api.workers.handlers.signup import SignupEventHandler


class OutboxWorker:
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        email_service: EmailService,
        redis_repository: RedisRepository,
    ) -> None:
        self.session_factory = session_factory
        self.email_service = email_service
        self.redis_repository = redis_repository

        self.handlers: dict[
            OutboxEventType,
            tuple[type[SignupEventHandler], str],
        ] = {
            OutboxEventType.SIGNUP_PROFILE_COMPLETED: (
                SignupEventHandler,
                "handle_signup_profile_completed",
            ),
        }

    def get_retry_time(self, attempt_count: int) -> datetime:
        retry_seconds = min(
            OUTBOX_RETRY_BASE_SECONDS * (2**attempt_count),
            OUTBOX_RETRY_MAX_SECONDS,
        )

        return datetime.now(UTC) + timedelta(seconds=retry_seconds)

    async def keep_lock_alive(
        self,
        message_id: UUID,
        stop_heartbeat: asyncio.Event,
    ) -> None:
        while True:
            try:
                await asyncio.wait_for(
                    stop_heartbeat.wait(),
                    timeout=OUTBOX_LOCK_HEARTBEAT_SECONDS,
                )
                return

            except TimeoutError:
                async with self.session_factory() as db:
                    repository = OutboxMessageRepository(db)
                    uow = UnitOfWork(db)

                    async with uow:
                        renewed = await repository.renew_lock(message_id)

                if not renewed:
                    return

    async def get_pending_messages(self) -> list[OutboxMessage]:
        stale_locked_before = datetime.now(UTC) - timedelta(seconds=OUTBOX_LOCK_LEASE_SECONDS)

        async with self.session_factory() as db:
            repository = OutboxMessageRepository(db)
            uow = UnitOfWork(db)

            async with uow:
                messages = await repository.get_pending_messages(
                    limit=1, stale_locked_before=stale_locked_before
                )

            return messages

    async def execute_handler(
        self,
        event_type: OutboxEventType,
        payload: SignupEmailPayload,
        idempotency_key: str,
    ) -> None:
        handler_config = self.handlers.get(event_type)

        if handler_config is None:
            raise OutboxEventNotSupportedError()

        handler_class, method_name = handler_config

        async with self.session_factory() as db:
            handler = handler_class(
                user_repository=UserRepository(db),
                email_service=self.email_service,
                signup_session_service=SignupSessionService(self.redis_repository),
            )

            handler_method: Callable[
                [SignupEmailPayload, str],
                Awaitable[None],
            ] = getattr(handler, method_name)

            await handler_method(payload, idempotency_key)

    async def process_message(self, message: OutboxMessage) -> None:
        try:
            try:
                event_type = OutboxEventType(message.event_type)

            except ValueError:
                raise OutboxEventNotSupportedError() from None

            payload = SignupEmailPayload.model_validate(message.payload)

            stop_heartbeat = asyncio.Event()

            heartbeat_task = asyncio.create_task(self.keep_lock_alive(message.id, stop_heartbeat))

            try:
                await self.execute_handler(
                    event_type=event_type, payload=payload, idempotency_key=str(message.id)
                )

            finally:
                stop_heartbeat.set()
                await heartbeat_task

        except Exception as exc:
            next_attempt = message.attempt_count + 1

            async with self.session_factory() as db:
                repository = OutboxMessageRepository(db)
                uow = UnitOfWork(db)

                async with uow:
                    if next_attempt >= OUTBOX_MAX_ATTEMPTS:
                        await repository.delete(message.id)

                    else:
                        retry_at = self.get_retry_time(message.attempt_count)

                        await repository.mark_as_failed(
                            message_id=message.id,
                            error=str(exc)[:4000],
                            retry_at=retry_at,
                        )

            return

        async with self.session_factory() as db:
            repository = OutboxMessageRepository(db)
            uow = UnitOfWork(db)

            async with uow:
                await repository.mark_as_processed(message.id)

    async def run(self) -> None:
        while True:
            messages = await self.get_pending_messages()

            if not messages:
                await asyncio.sleep(2)
                continue

            for message in messages:
                try:
                    await self.process_message(message)

                except Exception:
                    continue
