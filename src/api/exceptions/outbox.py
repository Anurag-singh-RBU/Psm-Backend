from api.exceptions.base import OutboxMessageError
from api.exceptions.enums import ExceptionMessage, ExceptionStatus


class OutboxEventNotSupportedError(OutboxMessageError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.OUTBOX_EVENT_NOT_SUPPORTED,
            status_code=ExceptionStatus.INTERNAL_SERVER_ERROR,
        )
