from api.core.security import decrypt_otp
from api.core.settings import get_settings
from api.exceptions.auth import UserNotFoundError
from api.repositories.user_repository import UserRepository
from api.schemas.auth import SendEmailRequest, SignupEmailPayload
from api.services.constants import SignupStatus
from api.services.email import EmailService
from api.services.signup_session import SignupSessionService
from api.templates.email_templates import render_signup_verification_email
from api.workers.constants import EmailSubject


class SignupEventHandler:
    def __init__(
        self,
        user_repository: UserRepository,
        email_service: EmailService,
        signup_session_service: SignupSessionService,
    ) -> None:
        self.user_repository = user_repository
        self.email_service = email_service
        self.signup_session_service = signup_session_service
        self.settings = get_settings()

        self.logo_url = (
            f"https://{self.settings.aws_cloudfront_domain.rstrip('/')}/avatars/logo.png"
        )

    async def handle_signup_profile_completed(
        self, payload: SignupEmailPayload, idempotency_key: str
    ) -> None:
        user = await self.user_repository.get_by_id(payload.user_id)

        if user is None:
            raise UserNotFoundError()

        otp = decrypt_otp(payload.encrypted_otp)

        email = SendEmailRequest(
            to=[user.email],
            subject=EmailSubject.SIGNUP_VERIFICATION,
            html=render_signup_verification_email(
                otp=otp.get_secret_value(), app_name=self.settings.app_name, logo_url=self.logo_url
            ),
        )

        await self.email_service.send_email(email, idempotency_key=idempotency_key)

        await self.signup_session_service.transition_status(
            session_id=payload.session_id,
            expected_status=SignupStatus.PROFILE_PENDING,
            new_status=SignupStatus.VERIFY_EMAIL,
            updates={},
        )
