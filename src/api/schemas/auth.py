from typing import Annotated
from uuid import UUID

from pydantic import (
    AfterValidator,
    BeforeValidator,
    EmailStr,
    Field,
    SecretStr,
)

from api.schemas.base import SchemaBase, custom_error, lowercase, strip_whitespace
from api.schemas.constants import (
    EMAIL_MAX_LENGTH,
    NAME_MAX_LENGTH,
    OTP_LENGTH,
    OTP_RE,
    PASSWORD_MAX_LENGTH,
    PASSWORD_MIN_LENGTH,
    USERNAME_MAX_LENGTH,
    USERNAME_MIN_LENGTH,
    USERNAME_RE,
    SignupStatus,
    ValidationMessage,
)


def normalize_email(email: EmailStr) -> EmailStr:
    email = lowercase(email)

    if isinstance(email, EmailStr) and len(email) > EMAIL_MAX_LENGTH:
        raise custom_error(ValidationMessage.EMAIL_TOO_LONG)

    return email


Email = Annotated[EmailStr, BeforeValidator(strip_whitespace), AfterValidator(normalize_email)]


def validate_username(username: str) -> str:
    username = lowercase(username)

    if not USERNAME_MIN_LENGTH < len(username) < USERNAME_MAX_LENGTH:
        raise custom_error(
            ValidationMessage.USERNAME_LENGTH,
            min_length=USERNAME_MIN_LENGTH + 1,
            max_length=USERNAME_MAX_LENGTH - 1,
        )

    if not USERNAME_RE.fullmatch(username):
        raise custom_error(ValidationMessage.USERNAME_FORMAT)


Username = Annotated[str, BeforeValidator(strip_whitespace), AfterValidator(validate_username)]


def validate_display_name(name: str) -> str:
    if len(name) > NAME_MAX_LENGTH:
        raise custom_error(ValidationMessage.NAME_TOO_LONG, max_length=NAME_MAX_LENGTH)

    return name


DisplayName = Annotated[
    str, BeforeValidator(strip_whitespace), AfterValidator(validate_display_name)
]


def validate_otp(value: SecretStr) -> SecretStr:
    if not OTP_RE.fullmatch(value.get_secret_value()):
        raise custom_error(ValidationMessage.OTP_FORMAT, length=OTP_LENGTH)
    return value


Otp = Annotated[SecretStr, BeforeValidator(strip_whitespace), AfterValidator(validate_otp)]


class RegisterRequest(SchemaBase):
    email: Email
    password: SecretStr = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)


class CompleteProfileRequest(SchemaBase):
    avatar_key: str | None = None
    username: Username
    first_name: DisplayName
    last_name: DisplayName


class LoginRequest(SchemaBase):
    email: Email
    password: SecretStr


class GoogleLoginRequest(SchemaBase):
    id_token: SecretStr


class VerifyEmailOTPRequest(SchemaBase):
    otp: Otp


class SignupStatusResponse(SchemaBase):
    current_status: SignupStatus


class ForgotPasswordRequest(SchemaBase):
    email: Email


class ResetPasswordRequest(SchemaBase):
    reset_token: SecretStr
    new_password: SecretStr = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)


class SignupSession(SchemaBase):
    email: Email
    password_hash: str
    status: SignupStatus = SignupStatus.PROFILE_PENDING
    username: Username | None = None
    first_name: DisplayName | None = None
    last_name: DisplayName | None = None
    avatar_key: str | None = None


class SendEmailRequest(SchemaBase):
    to: list[Email]
    subject: str
    html: str


class SignupEmailPayload(SchemaBase):
    session_id: str
    user_id: UUID
    encrypted_otp: str = Field(min_length=1)
