import warnings
from io import BytesIO

from PIL import Image, ImageFile, UnidentifiedImageError

from api.exceptions.image import (
    AnimatedImageNotAllowedError,
    ImageDimensionsExceededError,
    ImageSizeExceededError,
    ImageTypeNotAllowedError,
    InvalidImageError,
)
from api.validators.base import ValidationBase
from api.validators.constants import (
    IMAGE_CONTENT_TYPE_MAPPING,
    MAX_IMAGE_HEIGHT,
    MAX_IMAGE_PIXELS,
    MAX_IMAGE_SIZE,
    MAX_IMAGE_WIDTH,
    ImageFormat,
)

ImageFile.LOAD_TRUNCATED_IMAGES = False


class ImageValidator(ValidationBase):
    def validate(self, file_data: bytes, content_type: str) -> bool:
        if len(file_data) > MAX_IMAGE_SIZE:
            raise ImageSizeExceededError()

        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                image = Image.open(BytesIO(file_data))

        except (Image.DecompressionBombError, Image.DecompressionBombWarning) as e:
            raise ImageDimensionsExceededError() from e

        except (UnidentifiedImageError, OSError) as e:
            raise InvalidImageError() from e

        allowed_formats = {f.value for f in ImageFormat}
        expected_content_type = IMAGE_CONTENT_TYPE_MAPPING.get(image.format)

        if image.format not in allowed_formats or content_type != expected_content_type:
            raise ImageTypeNotAllowedError()

        width, height = image.size
        pixels = width * height

        if width > MAX_IMAGE_WIDTH or height > MAX_IMAGE_HEIGHT or pixels > MAX_IMAGE_PIXELS:
            raise ImageDimensionsExceededError()

        if getattr(image, "is_animated", False):
            raise AnimatedImageNotAllowedError()

        try:
            image.verify()

            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)

                image = Image.open(BytesIO(file_data))
                image.load()

        except (Image.DecompressionBombError, Image.DecompressionBombWarning) as e:
            raise ImageDimensionsExceededError() from e

        except (UnidentifiedImageError, OSError) as e:
            raise InvalidImageError() from e

        return True
