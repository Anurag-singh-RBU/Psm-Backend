import httpx
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from api.core.redis import redis_client
from api.repositories.redis_repository import RedisRepository
from api.services.email import EmailService
from api.workers.outbox_worker import OutboxWorker


class OutboxWorkerInit:
    def __init__(
        self, session_factory: async_sessionmaker[AsyncSession], http_client: httpx.AsyncClient
    ) -> None:
        self.session_factory = session_factory
        self.http_client = http_client

    def initialize(self) -> OutboxWorker:
        email_service = EmailService(self.http_client)
        redis_repository = RedisRepository(redis_client)

        return OutboxWorker(
            session_factory=self.session_factory,
            email_service=email_service,
            redis_repository=redis_repository,
        )
