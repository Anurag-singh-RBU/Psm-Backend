from typing import Annotated

from fastapi import Depends

from api.core.database import DbSessionDep
from api.core.redis import redis_client as redis
from api.repositories.auth_identity_repository import AuthIdentityRepository
from api.repositories.auth_session_repository import AuthSessionRepository
from api.repositories.email_verification_token_repository import EmailVerificationTokenRepository
from api.repositories.outbox_messages_repository import OutboxMessageRepository
from api.repositories.redis_repository import RedisRepository
from api.repositories.user_repository import UserRepository


def get_redis_repository() -> RedisRepository:
    return RedisRepository(redis)


RedisRepositoryDep = Annotated[RedisRepository, Depends(get_redis_repository)]


def get_user_repository(db: DbSessionDep) -> UserRepository:
    return UserRepository(db)


UserRepositoryDep = Annotated[UserRepository, Depends(get_user_repository)]


def get_auth_session_repository(db: DbSessionDep) -> AuthSessionRepository:
    return AuthSessionRepository(db)


AuthSessionRepositoryDep = Annotated[AuthSessionRepository, Depends(get_auth_session_repository)]


def get_auth_identity_repository(db: DbSessionDep) -> AuthIdentityRepository:
    return AuthIdentityRepository(db)


AuthIdentityRepositoryDep = Annotated[AuthIdentityRepository, Depends(get_auth_identity_repository)]


def get_outbox_message_repository(db: DbSessionDep) -> OutboxMessageRepository:
    return OutboxMessageRepository(db)


OutboxMessageRepositoryDep = Annotated[
    OutboxMessageRepository, Depends(get_outbox_message_repository)
]


def get_email_verification_token_repository(db: DbSessionDep) -> EmailVerificationTokenRepository:
    return EmailVerificationTokenRepository(db)


EmailVerificationTokenRepositoryDep = Annotated[
    EmailVerificationTokenRepository, Depends(get_email_verification_token_repository)
]
