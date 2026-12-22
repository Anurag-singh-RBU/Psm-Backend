import secrets
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from uuid import uuid4 as UUID

import jwt

from api.core.constants import REFRESH_TOKEN_BYTES, JWTClaims, TokenType
from api.core.settings import get_settings

settings = get_settings()


def create_access_token(user_id: UUID, username: str) -> str:
    now = datetime.now(UTC)

    expires_at = now + timedelta(minutes=settings.access_token_expire_minutes)

    payload = {
        JWTClaims.SUBJECT: str(user_id),
        JWTClaims.USERNAME: username,
        JWTClaims.TOKEN_ID: str(UUID()),
        JWTClaims.TOKEN_TYPE: TokenType.ACCESS,
        JWTClaims.ISSUED_AT: now,
        JWTClaims.EXPIRES_AT: expires_at,
    }

    token = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )

    return token


def decode_access_token(token: str) -> dict:
    payload = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
        options={
            "require": [
                JWTClaims.SUBJECT,
                JWTClaims.USERNAME,
                JWTClaims.TOKEN_ID,
                JWTClaims.TOKEN_TYPE,
                JWTClaims.ISSUED_AT,
                JWTClaims.EXPIRES_AT,
            ]
        },
    )

    if payload[JWTClaims.TOKEN_TYPE] != TokenType.ACCESS:
        raise jwt.InvalidTokenError()

    return payload


def create_refresh_token() -> str:
    return secrets.token_urlsafe(REFRESH_TOKEN_BYTES)


def hash_refresh_token(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def get_refresh_token_expiry() -> datetime:
    return datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)
