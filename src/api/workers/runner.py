import asyncio
from contextlib import suppress

import httpx
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from api.initializers.outbox_worker import OutboxWorkerInit


class OutboxWorkerRunner:
    def __init__(self, initializer: OutboxWorkerInit) -> None:
        self.initializer = initializer
        self.task: asyncio.Task[None] | None = None

    @classmethod
    def create(
        cls,
        session_factory: async_sessionmaker[AsyncSession],
        http_client: httpx.AsyncClient,
    ) -> "OutboxWorkerRunner":  # noqa: UP037
        initializer = OutboxWorkerInit(session_factory=session_factory, http_client=http_client)

        return cls(initializer)

    def start(self) -> None:
        if self.task is not None and not self.task.done():
            return

        worker = self.initializer.initialize()
        self.task = asyncio.create_task(worker.run())

    async def stop(self) -> None:
        if self.task is None:
            return

        self.task.cancel()

        with suppress(asyncio.CancelledError):
            await self.task

        self.task = None
