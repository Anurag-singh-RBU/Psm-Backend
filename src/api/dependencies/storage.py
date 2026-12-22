from typing import Annotated

from fastapi import Depends, Request
from mypy_boto3_s3 import S3Client


def get_s3_client(request: Request) -> S3Client:
    return request.app.state.s3_client


S3ClientDep = Annotated[S3Client, Depends(get_s3_client)]
