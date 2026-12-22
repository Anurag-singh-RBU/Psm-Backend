from enum import StrEnum

PASSWORD_HASH_CONCURRENCY = 2
REFRESH_TOKEN_BYTES = 32

USERNAME_BATCH_SIZE = 1000

USERNAME_BLOOM_FILTER_KEY = "xpire:usernames"
USERNAME_BLOOM_FILTER_ERROR_RATE = 0.001
USERNAME_BLOOM_FILTER_CAPACITY = 100_000
USERNAME_BLOOM_FILTER_EXPANSION = 2

OTP_EXPIRY_SECONDS = 300


class JWTClaims(StrEnum):
    SUBJECT = "sub"
    USERNAME = "username"
    TOKEN_ID = "jti"
    TOKEN_TYPE = "token_type"
    ISSUED_AT = "iat"
    EXPIRES_AT = "exp"


class TokenType(StrEnum):
    ACCESS = "access"
    REFRESH = "refresh"
