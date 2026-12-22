from datetime import UTC, datetime
from uuid import UUID

from api.core.constants import USERNAME_BLOOM_FILTER_KEY
from api.core.jwt import (
    create_access_token,
    create_refresh_token,
    get_refresh_token_expiry,
    hash_refresh_token,
)
from api.core.security import (
    encrypt_otp,
    generate_otp,
    get_otp_expiry,
    hash_otp,
    hash_secret,
    verify_google_token,
    verify_secret,
)
from api.dependencies.uow import UoW
from api.exceptions.auth import (
    EmailNotVerifiedError,
    InvalidCredentialsError,
    RateLimitExceededError,
    SignupSessionInvalidStateError,
    SignupSessionNotFoundError,
    UserAlreadyExistsError,
    UsernameAlreadyExistsError,
)
from api.models.constants import IdentityProvider, LoginMethod
from api.models.email_verification_token import EmailVerificationToken
from api.models.outbox_message import OutboxMessage
from api.models.user import User
from api.repositories.dependencies import (
    AuthIdentityRepositoryDep,
    AuthSessionRepositoryDep,
    EmailVerificationTokenRepositoryDep,
    OutboxMessageRepositoryDep,
    RedisRepositoryDep,
    UserRepositoryDep,
)
from api.schemas.auth import RegisterRequest, SignupSession
from api.schemas.constants import SignupStatus
from api.services.constants import (
    DUMMY_PASSWORD_HASH,
    LOGIN_EMAIL_RATE_LIMIT,
    LOGIN_EMAIL_RATE_LIMIT_WINDOW,
    LOGIN_IP_RATE_LIMIT,
    LOGIN_IP_RATE_LIMIT_WINDOW,
    LOGIN_RATE_LIMIT_EMAIL_KEY_PREFIX,
    LOGIN_RATE_LIMIT_IP_KEY_PREFIX,
    OutboxEventType,
)
from api.services.dependencies import RateLimiterServiceDep, SignupSessionServiceDep


class AuthService:
    def __init__(
        self,
        user_repository: UserRepositoryDep,
        auth_session_repository: AuthSessionRepositoryDep,
        rate_limiter_service: RateLimiterServiceDep,
        auth_identity_repository: AuthIdentityRepositoryDep,
        signup_session_service: SignupSessionServiceDep,
        redis_repository: RedisRepositoryDep,
        outbox_message_repository: OutboxMessageRepositoryDep,
        email_verification_token_repository: EmailVerificationTokenRepositoryDep,
        uow: UoW,
    ) -> None:
        self.user_repository = user_repository
        self.auth_session_repository = auth_session_repository
        self.rate_limiter_service = rate_limiter_service
        self.auth_identity_repository = auth_identity_repository
        self.signup_session_service = signup_session_service
        self.redis_repository = redis_repository
        self.email_verification_token_repository = email_verification_token_repository
        self.outbox_message_repository = outbox_message_repository
        self.uow = uow

    async def check_rate_limit(self, email: str, client_ip: str) -> None:
        email_key = f"{LOGIN_RATE_LIMIT_EMAIL_KEY_PREFIX}{email}"

        ip_key = f"{LOGIN_RATE_LIMIT_IP_KEY_PREFIX}{client_ip}"

        ip_attempts = await self.rate_limiter_service.check_rate_limit(
            key=ip_key, limit=LOGIN_IP_RATE_LIMIT, window=LOGIN_IP_RATE_LIMIT_WINDOW
        )

        if not ip_attempts:
            raise RateLimitExceededError()

        email_attempts = await self.rate_limiter_service.check_rate_limit(
            key=email_key, limit=LOGIN_EMAIL_RATE_LIMIT, window=LOGIN_EMAIL_RATE_LIMIT_WINDOW
        )

        if not email_attempts:
            raise RateLimitExceededError()

    async def get_user(self, email: str) -> User | None:
        return await self.user_repository.get_by_email_for_login(email)

    async def verify_password(self, user: User | None, password: str) -> bool:
        if user is None:
            await verify_secret(secret=password, hashed_secret=DUMMY_PASSWORD_HASH)
            return False

        return await verify_secret(secret=password, hashed_secret=user.password_hash)

    async def create_auth_session(self, user_id: UUID, username: str) -> tuple[str, str]:
        refresh_token = create_refresh_token()
        refresh_token_hash = hash_refresh_token(refresh_token)
        expires_at = get_refresh_token_expiry()

        await self.auth_session_repository.create(
            user_id=user_id, refresh_token_hash=refresh_token_hash, expires_at=expires_at
        )

        access_token = create_access_token(user_id=user_id, username=username)

        return access_token, refresh_token

    async def login(self, email: str, password: str, client_ip: str):
        await self.check_rate_limit(email=email, client_ip=client_ip)

        user = await self.get_user(email=email)

        is_password_valid = await self.verify_password(user=user, password=password)

        if not is_password_valid or user is None:
            raise InvalidCredentialsError()

        is_email_verified = user.email_verified_at is not None

        if not is_email_verified:
            raise EmailNotVerifiedError()

        async with self.uow:
            access_token, refresh_token = await self.create_auth_session(
                user_id=user.id, username=user.name
            )
            await self.user_repository.record_login(user_id=user.id, method=LoginMethod.PASSWORD)

        return access_token, refresh_token

    async def login_with_google(self, google_token: str) -> tuple[str, str]:
        payload = await verify_google_token(token=google_token)

        if not payload["email_verified"]:
            raise InvalidCredentialsError()

        identity = await self.auth_identity_repository.get_by_provider_and_subject(
            provider=IdentityProvider.GOOGLE,
            provider_subject=payload["sub"],
        )

        if identity is None:
            user = await self.user_repository.get_by_id(identity.user_id)

            if user is None:
                raise InvalidCredentialsError()

        else:
            user = await self.user_repository.get_by_email_for_login(email=payload["email"])

            if user is None:
                raise InvalidCredentialsError()

            async with self.uow:
                await self.auth_identity_repository.create(
                    user_id=user.id,
                    provider=IdentityProvider.GOOGLE,
                    provider_subject=payload["sub"],
                )

        is_email_verified = user.email_verified_at is not None

        if not is_email_verified:
            raise EmailNotVerifiedError()

        async with self.uow:
            access_token, refresh_token = await self.create_auth_session(
                user_id=user.id, username=user.name
            )
            await self.user_repository.record_login(user_id=user.id, method=LoginMethod.GOOGLE)

        return access_token, refresh_token

    async def is_username_available(self, username: str) -> bool:
        possibly_exists = await self.redis_repository.bloom_exists(
            key=USERNAME_BLOOM_FILTER_KEY, item=username
        )

        if not possibly_exists:
            return True

        return not await self.user_repository.username_exists(username)

    async def start_signup(self, request: RegisterRequest) -> None:
        email_exists = await self.user_repository.email_exists(email=str(request.email))

        if email_exists:
            raise UserAlreadyExistsError()

        password_hash = await hash_secret(request.password.get_secret_value())

        session = SignupSession(
            email=request.email, password_hash=password_hash, status=SignupStatus.PROFILE_PENDING
        )

        await self.signup_session_service.create_session(session)

    async def complete_profile(
        self,
        session_id: str,
        username: str,
        first_name: str,
        last_name: str,
        avatar_key: str | None = None,
    ) -> None:
        session = await self.signup_session_service.get_session(session_id)

        if session is None:
            raise SignupSessionNotFoundError()

        if session.status != SignupStatus.PROFILE_PENDING:
            raise SignupSessionInvalidStateError()

        if not await self.is_username_available(username):
            raise UsernameAlreadyExistsError()

        now = datetime.now(UTC)
        otp = generate_otp()
        otp_hash = hash_otp(otp)
        otp_expiry = get_otp_expiry()

        user = User(
            email=str(session.email),
            password_hash=session.password_hash,
            username=username,
            first_name=first_name,
            last_name=last_name,
            avatar_key=avatar_key,
            email_verified_at=None,
        )

        token = EmailVerificationToken(
            otp_hash=otp_hash, expires_at=otp_expiry, last_sent_at=now, failed_attempts=0
        )

        user.email_verification_token = token

        async with self.uow:
            await self.user_repository.create(user)
            await self.uow.db.flush()

            outbox_message = OutboxMessage(
                event_type=OutboxEventType.SIGNUP_PROFILE_COMPLETED,
                payload={
                    "session_id": session_id,
                    "user_id": str(user.id),
                    "encrypted_otp": encrypt_otp(otp),
                },
                idempotency_key=f"{OutboxEventType.SIGNUP_PROFILE_COMPLETED}:{user.id}",
            )

            await self.outbox_message_repository.create(outbox_message)

            await self.email_verification_token_repository.delete_consumed_tokens(user_id=user.id)
