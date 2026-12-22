from api.exceptions.base import AuthenticationError
from api.exceptions.enums import ExceptionMessage, ExceptionStatus


class InvalidCredentialsError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.INVALID_CREDENTIALS, status_code=ExceptionStatus.UNAUTHORIZED
        )


class EmailNotVerifiedError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.EMAIL_NOT_VERIFIED, status_code=ExceptionStatus.FORBIDDEN
        )


class UserAlreadyExistsError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.USER_ALREADY_EXISTS, status_code=ExceptionStatus.CONFLICT
        )


class UserNotFoundError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.USER_NOT_FOUND, status_code=ExceptionStatus.NOT_FOUND
        )


class RateLimitExceededError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.RATE_LIMIT_EXCEEDED,
            status_code=ExceptionStatus.TOO_MANY_REQUESTS,
        )


class SignupSessionNotFoundError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.SESSION_NOT_FOUND, status_code=ExceptionStatus.NOT_FOUND
        )


class SignupSessionInvalidStateError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.INVALID_SESSION_STATE, status_code=ExceptionStatus.BAD_REQUEST
        )


class UsernameAlreadyExistsError(AuthenticationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.USERNAME_ALREADY_EXISTS, status_code=ExceptionStatus.CONFLICT
        )
