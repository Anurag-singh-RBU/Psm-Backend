import asyncio
import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

from argon2 import PasswordHasher
from argon2.exceptions import HashingError, VerificationError
from cryptography.fernet import Fernet
from google.auth.transport import requests
from google.oauth2 import id_token

from api.core.constants import OTP_EXPIRY_SECONDS, PASSWORD_HASH_CONCURRENCY
from api.core.settings import get_settings
from api.exceptions.auth import InvalidCredentialsError
from api.schemas.auth import Otp
from api.schemas.constants import OTP_LENGTH

password_hasher = PasswordHasher()
password_semaphore = asyncio.Semaphore(PASSWORD_HASH_CONCURRENCY)

settings = get_settings()


async def hash_secret(secret: str) -> str:
    async with password_semaphore:
        return await asyncio.to_thread(password_hasher.hash, secret)


async def verify_secret(secret: str, hashed_secret: str) -> bool:
    try:
        async with password_semaphore:
            return await asyncio.to_thread(password_hasher.verify, hashed_secret, secret)

    except VerificationError, HashingError:
        return False


async def verify_google_token(token: str) -> dict:
    try:
        payload = await asyncio.to_thread(
            id_token.verify_oauth2_token,
            token,
            requests.Request(),
            settings.google_client_id,
        )

    except ValueError as e:
        raise InvalidCredentialsError() from e

    return payload


def generate_otp() -> str:
    return f"{secrets.randbelow(10**OTP_LENGTH):0{OTP_LENGTH}d}"


def hash_otp(otp: str) -> str:
    return hmac.new(
        key=settings.otp_secret_key.get_secret_value().encode(),
        msg=otp.encode(),
        digestmod=hashlib.sha256,
    ).hexdigest()


def verify_otp(otp: Otp, hashed_otp: str) -> bool:
    generated_hash = hash_otp(otp.get_secret_value())

    return hmac.compare_digest(generated_hash, hashed_otp)


def get_otp_expiry() -> datetime:
    return datetime.now(UTC) + timedelta(seconds=OTP_EXPIRY_SECONDS)


def get_otp_fernet() -> Fernet:
    encryption_key = settings.otp_encryption_key.get_secret_value()

    return Fernet(encryption_key.encode())


def encrypt_otp(otp: Otp) -> str:
    fernet = get_otp_fernet()

    encrypted_otp = fernet.encrypt(otp.get_secret_value().encode())

    return encrypted_otp.decode()


def decrypt_otp(encrypted_otp: str) -> Otp:
    fernet = get_otp_fernet()

    decrypted_otp = fernet.decrypt(encrypted_otp.encode())

    return Otp(decrypted_otp.decode())
