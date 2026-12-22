from starlette import status

from api.exceptions.enums import ExceptionMessage


class AppException(Exception):
    def __init__(
        self, message: str, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    ) -> None:
        self.message = message
        self.status_code = status_code

        super().__init__(message)


class AuthenticationError(AppException):
    def __init__(self, message, status_code) -> None:
        super().__init__(message, status_code)


class OutboxMessageError(AppException):
    def __init__(self, message, status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR) -> None:
        super().__init__(message, status_code)


class ImageValidationError(AppException):
    def __init__(self, message: str, status_code: int = status.HTTP_400_BAD_REQUEST) -> None:
        super().__init__(message, status_code)


class EmailDeliveryError(AppException):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.DELIVERY_FAILED, status_code=status.HTTP_502_BAD_GATEWAY
        )
