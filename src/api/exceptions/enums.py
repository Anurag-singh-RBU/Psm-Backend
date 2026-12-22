from enum import IntEnum, StrEnum

from alembic.util import status


class ExceptionMessage(StrEnum):
    INTERNAL_SERVER_ERROR = "An unexpected error occurred."
    INVALID_CREDENTIALS = "Invalid email or password."
    EMAIL_NOT_VERIFIED = "Email not verified."
    RATE_LIMIT_EXCEEDED = "Too many attempts. Please try again later."
    IMAGE_SIZE_EXCEEDED = "Image is too large. Max {max_size_mb} MB."
    IMAGE_TYPE_NOT_ALLOWED = "Unsupported format. Use JPG, PNG or WebP."
    IMAGE_UPLOAD_ERROR = "Upload failed. Please try again."
    INVALID_IMAGE = "Invalid or damaged image."
    IMAGE_VERIFICATION_FAILED = "Couldn't verify image. Try another."
    IMAGE_DIMENSIONS_EXCEEDED = "Image dimensions are too large"
    ANIMATED_IMAGE_NOT_ALLOWED = "Animated images aren't supported"
    USER_ALREADY_EXISTS = "User already exists. Please log in instead."
    SESSION_NOT_FOUND = "This session has expired."
    INVALID_SESSION_STATE = "This step is no longer valid."
    USERNAME_ALREADY_EXISTS = "This username is already taken."
    OUTBOX_EVENT_NOT_SUPPORTED = "Unsupported outbox event type."
    DELIVERY_FAILED = "Unable to send email."
    USER_NOT_FOUND = "User not found"


class ExceptionStatus(IntEnum):
    UNAUTHORIZED = status.HTTP_401_UNAUTHORIZED
    FORBIDDEN = status.HTTP_403_FORBIDDEN
    NOT_FOUND = status.HTTP_404_NOT_FOUND
    TOO_MANY_REQUESTS = status.HTTP_429_TOO_MANY_REQUESTS
    INTERNAL_SERVER_ERROR = status.HTTP_500_INTERNAL_SERVER_ERROR
    BAD_REQUEST = status.HTTP_400_BAD_REQUEST
    CONFLICT = status.HTTP_409_CONFLICT
    BAD_GATEWAY = status.HTTP_502_BAD_GATEWAY
