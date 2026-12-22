from api.validators.dependencies import ImageValidatorDep


class MediaService:
    def __init__(self, image_validator: ImageValidatorDep):
        self.image_validator = image_validator

    def validate_image(self, file_data: bytes, content_type: str) -> bool:

        return self.image_validator.validate(
            file_data=file_data,
            content_type=content_type,
        )
