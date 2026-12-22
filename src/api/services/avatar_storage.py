from http import HTTPStatus

from botocore.exceptions import ClientError

from api.core.settings import get_settings
from api.exceptions.base import ImageValidationError
from api.exceptions.image import ImageUploadError
from api.services.constants import S3Operation
from api.services.dependencies import MediaServiceDep, StorageServiceDep


class AvatarService:
    def __init__(self, s3_storage: StorageServiceDep, media_service: MediaServiceDep):
        self.s3_storage = s3_storage
        self.media_service = media_service
        self.settings = get_settings()

    def generate_upload_url(self, user_id: str, content_type: str) -> dict[str, str]:
        object_key = f"avatars/{user_id}"

        upload_url = self.s3_storage.generate_presigned_url(
            bucket_name=self.settings.aws_s3_avatars_bucket_name,
            object_key=object_key,
            client_method=S3Operation.UPLOAD,
            expiration=self.settings.aws_s3_presigned_url_expiration,
            content_type=content_type,
        )

        return {"upload_url": upload_url, "object_key": object_key}

    def generate_download_url(self, object_key: str) -> str:
        return f"https://{self.settings.aws_cloudfront_domain}/{object_key}"

    def delete_avatar(self, key: str) -> None:
        self.s3_storage.delete_file(
            bucket_name=self.settings.aws_s3_avatars_bucket_name, object_key=key
        )

    def verify_upload(self, object_key: str) -> None:
        bucket = self.settings.aws_s3_avatars_bucket_name

        try:
            metadata = self.s3_storage.get_file_metadata(bucket_name=bucket, object_key=object_key)

        except ClientError as e:
            status_code = e.response.get("ResponseMetadata", {}).get("HTTPStatusCode")

            if status_code == HTTPStatus.NOT_FOUND:
                raise ImageUploadError() from e

            raise ImageUploadError() from e

        try:
            file_data = self.s3_storage.download_file(bucket_name=bucket, object_key=object_key)

            self.media_service.validate_image(
                file_data=file_data, content_type=metadata["ContentType"]
            )

        except ImageValidationError:
            self.delete_avatar(key=object_key)
            raise

        except ClientError as e:
            raise ImageUploadError() from e
