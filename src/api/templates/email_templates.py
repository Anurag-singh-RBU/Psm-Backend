from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from api.core.constants import OTP_EXPIRY_SECONDS

_TEMPLATE_DIR = Path(__file__).resolve().parents[1] / "templates" / "emails"
_TEMPLATES = Environment(
    loader=FileSystemLoader(_TEMPLATE_DIR),
    autoescape=select_autoescape(("html", "xml")),
)


def render_signup_verification_email(otp: str, app_name: str, logo_url: str) -> str:
    template = _TEMPLATES.get_template("signup_verification.html")
    return template.render(
        otp=otp, app_name=app_name, logo_url=logo_url, expiry_minutes=OTP_EXPIRY_SECONDS // 60
    )
