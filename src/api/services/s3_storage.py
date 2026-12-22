from mypy_boto3_s3 import S3Client

from api.services.constants import S3Operation


class S3StorageService:
    def __init__(self, s3_client: S3Client):
        self.s3_client = s3_client

    def upload_file(
        self, bucket_name: str, object_key: str, file: bytes, content_type: str
    ) -> None:
        self.s3_client.put_object(
            Bucket=bucket_name, Key=object_key, Body=file, ContentType=content_type
        )

    def delete_file(self, bucket_name: str, object_key: str) -> None:
        self.s3_client.delete_object(Bucket=bucket_name, Key=object_key)

    def download_file(self, bucket_name: str, object_key: str) -> bytes:
        response = self.s3_client.get_object(Bucket=bucket_name, Key=object_key)

        return response["Body"].read()

    def generate_presigned_url(
        self,
        bucket_name: str,
        client_method: S3Operation,
        object_key: str,
        expiration: int,
        content_type: str | None = None,
    ) -> str:
        params = {
            "Bucket": bucket_name,
            "Key": object_key,
        }

        if content_type is not None:
            params["ContentType"] = content_type

        return self.s3_client.generate_presigned_url(
            ClientMethod=client_method.value, Params=params, ExpiresIn=expiration
        )

    def get_file_metadata(self, bucket_name: str, object_key: str) -> dict:
        return self.s3_client.head_object(Bucket=bucket_name, Key=object_key)
