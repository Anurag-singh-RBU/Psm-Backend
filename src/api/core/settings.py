from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

Env = Literal["dev", "prod"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.dev", validate_default=True, case_sensitive=False
    )

    app_env: Env
    app_name: str = "XPIRE"
    app_version: str = "1.0.0"

    db_host: str
    db_server: int = 5432
    db_name: str
    db_user: str
    db_secret: SecretStr

    redis_url: str

    jwt_secret_key: str
    jwt_algorithm: str

    access_token_expire_minutes: int
    refresh_token_expire_days: int

    google_client_id: str

    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str
    aws_s3_avatars_bucket_name: str
    aws_s3_presigned_url_expiry: int = 900
    aws_cloudfront_domain: str

    otp_secret_key: SecretStr
    otp_encryption_key: SecretStr

    resend_api_key: SecretStr
    resend_from_email: str

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+asyncpg",
            username=self.db_user,
            password=self.db_secret.get_secret_value(),
            host=self.db_host,
            port=self.db_server,
            database=self.db_name,
        )


def get_settings() -> Settings:
    return Settings()
