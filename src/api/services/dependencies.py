from typing import Annotated

from fastapi import Depends

from api.dependencies.http import HTTPClientDep
from api.dependencies.storage import S3ClientDep
from api.dependencies.uow import UoW
from api.repositories.dependencies import (
    AuthIdentityRepositoryDep,
    AuthSessionRepositoryDep,
    EmailVerificationTokenRepositoryDep,
    OutboxMessageRepositoryDep,
    RedisRepositoryDep,
    UserRepositoryDep,
)
from api.services.auth import AuthService
from api.services.email import EmailService
from api.services.media import MediaService
from api.services.rate_limiter import RateLimiterService
from api.services.s3_storage import S3StorageService
from api.services.signup_session import SignupSessionService
from api.validators.dependencies import ImageValidatorDep


def get_rate_limiter_service(redis_repository: RedisRepositoryDep) -> RateLimiterService:
    return RateLimiterService(redis_repository)


RateLimiterServiceDep = Annotated[RateLimiterService, Depends(get_rate_limiter_service)]


def get_storage_service(s3: S3ClientDep) -> S3StorageService:
    return S3StorageService(s3_client=s3)


StorageServiceDep = Annotated[S3StorageService, Depends(get_storage_service)]


def get_media_service(image_validator: ImageValidatorDep) -> MediaService:
    return MediaService(image_validator=image_validator)


MediaServiceDep = Annotated[MediaService, Depends(get_media_service)]


def get_signup_service(redis_repository: RedisRepositoryDep) -> SignupSessionService:
    return SignupSessionService(redis_repository)


SignupSessionServiceDep = Annotated[SignupSessionService, Depends(get_signup_service)]


def get_email_service(http_client: HTTPClientDep) -> EmailService:
    return EmailService(http_client)


EmailServiceDep = Annotated[EmailService, Depends(get_email_service)]


def get_auth_service(
    user_repository: UserRepositoryDep,
    auth_session_repository: AuthSessionRepositoryDep,
    rate_limiter_service: RateLimiterServiceDep,
    auth_identity_repository: AuthIdentityRepositoryDep,
    signup_session_service: SignupSessionServiceDep,
    redis_repository: RedisRepositoryDep,
    outbox_message_repository: OutboxMessageRepositoryDep,
    email_verification_token_repository: EmailVerificationTokenRepositoryDep,
    uow: UoW,
) -> AuthService:
    return AuthService(
        user_repository=user_repository,
        auth_session_repository=auth_session_repository,
        rate_limiter_service=rate_limiter_service,
        auth_identity_repository=auth_identity_repository,
        signup_session_service=signup_session_service,
        redis_repository=redis_repository,
        outbox_message_repository=outbox_message_repository,
        email_verification_token_repository=email_verification_token_repository,
        uow=uow,
    )


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
