from api.exceptions.base import ImageValidationError
from api.exceptions.enums import ExceptionMessage, ExceptionStatus
from api.validators.constants import MAX_IMAGE_SIZE


class ImageSizeExceededError(ImageValidationError):
    def __init__(self, max_size_bytes: int = MAX_IMAGE_SIZE):
        max_size_mb = max_size_bytes // (1024 * 1024)

        message = ExceptionMessage.IMAGE_SIZE_EXCEEDED.format(max_size_mb=max_size_mb)
        super().__init__(message)


class ImageTypeNotAllowedError(ImageValidationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.IMAGE_TYPE_NOT_ALLOWED, status_code=ExceptionStatus.BAD_REQUEST
        )


class ImageUploadError(ImageValidationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.IMAGE_UPLOAD_ERROR, status_code=ExceptionStatus.BAD_REQUEST
        )


class InvalidImageError(ImageValidationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.INVALID_IMAGE, status_code=ExceptionStatus.BAD_REQUEST
        )


class ImageDimensionsExceededError(ImageValidationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.IMAGE_DIMENSIONS_EXCEEDED,
            status_code=ExceptionStatus.BAD_REQUEST,
        )


class AnimatedImageNotAllowedError(ImageValidationError):
    def __init__(self) -> None:
        super().__init__(
            message=ExceptionMessage.ANIMATED_IMAGE_NOT_ALLOWED,
            status_code=ExceptionStatus.BAD_REQUEST,
        )
