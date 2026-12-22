import re
from enum import StrEnum

EMAIL_MAX_LENGTH = 320
USERNAME_MIN_LENGTH = 2
USERNAME_MAX_LENGTH = 31
USERNAME_PATTERN = r"[a-z0-9_]+"
NAME_MAX_LENGTH = 100
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
OTP_LENGTH = 6

USERNAME_RE = re.compile(USERNAME_PATTERN)
OTP_RE = re.compile(f"[0-9]{{{OTP_LENGTH}}}")


class ValidationMessage(StrEnum):
    EMAIL_TOO_LONG = "Email is too long"
    USERNAME_LENGTH = "Use {min_length} to {max_length} characters"
    USERNAME_FORMAT = "Use only letters, numbers and underscores"
    NAME_TOO_LONG = "Use {max_length} characters or fewer"
    OTP_FORMAT = "Enter the {length} digit code"
    INVALID_AUTHORIZATION_RESPONSE = "Exactly one of 'code' or 'error' must be provided."


class SignupStatus(StrEnum):
    REGISTER = "register"
    COMPLETE_PROFILE = "complete_profile"
    VERIFY_EMAIL = "verify_email"
    VERIFIED = "verified"
