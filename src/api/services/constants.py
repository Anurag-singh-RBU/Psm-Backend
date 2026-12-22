from enum import StrEnum

LOGIN_RATE_LIMIT_EMAIL_KEY_PREFIX = "login:email:"
LOGIN_RATE_LIMIT_IP_KEY_PREFIX = "login:ip:"

LOGIN_EMAIL_RATE_LIMIT = 5
LOGIN_EMAIL_RATE_LIMIT_WINDOW = 900

LOGIN_IP_RATE_LIMIT = 20
LOGIN_IP_RATE_LIMIT_WINDOW = 900

DUMMY_PASSWORD_HASH = "$argon2id$v=19$m=65536,t=3,p=4$l0RSLnOPx+EvHzIdmVg2zA$oIrPdf5LHvBQ2m5Rh0dQX89ys74kmfsKdXqA3riLr+U"

SIGNUP_SESSION_TTL = 1800

GMAIL_OAUTH_STATE_KEY_PREFIX = "gmail:oauth:state"
GMAIL_REFRESH_TOKEN_KEY = "xpire:integrations:gmail:refresh_token"
GMAIL_OAUTH_STATE_TTL = 600
GMAIL_AUTHORIZATION_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GMAIL_TOKEN_URL = "https://oauth2.googleapis.com/token"

RESEND_API_URL = "https://api.resend.com/emails"


class S3Operation(StrEnum):
    UPLOAD = "put_object"
    DOWNLOAD = "get_object"


class SignupStatus(StrEnum):
    PROFILE_PENDING = "profile_pending"
    OTP_PENDING = "otp_pending"


class OutboxEventType(StrEnum):
    SIGNUP_PROFILE_COMPLETED = "signup.profile_completed"
