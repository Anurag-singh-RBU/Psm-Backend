from typing import Annotated

from fastapi import Depends

from api.validators.image import ImageValidator


def get_image_validator() -> ImageValidator:
    return ImageValidator()


ImageValidatorDep = Annotated[ImageValidator, Depends(get_image_validator)]
