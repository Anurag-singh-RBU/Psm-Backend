import boto3

from api.core.settings import get_settings


def create_s3_client():
    settings = get_settings()

    return boto3.client(
        "s3",
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
        region_name=settings.aws_region,
    )
