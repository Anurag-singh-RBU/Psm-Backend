import httpx
from pydantic import ValidationError

from api.core.settings import get_settings
from api.exceptions.base import EmailDeliveryError
from api.schemas.auth import SendEmailRequest
from api.services.constants import RESEND_API_URL


class EmailService:
    def __init__(self, http_client: httpx.AsyncClient) -> None:
        self.http_client = http_client
        self.settings = get_settings()

    async def send_email(
        self,
        email: SendEmailRequest,
        idempotency_key: str | None = None,
    ) -> dict:
        payload = {
            "from": self.settings.resend_from_email,
            "to": email.to,
            "subject": email.subject,
            "html": email.html,
        }

        headers = {
            "Authorization": (f"Bearer {self.settings.resend_api_key.get_secret_value()}"),
            "Content-Type": "application/json",
        }
        if idempotency_key is not None:
            headers["Idempotency-Key"] = idempotency_key
        try:
            response = await self.http_client.post(
                url=f"{RESEND_API_URL}", json=payload, headers=headers
            )

            response.raise_for_status()

            return response.json()

        except httpx.TimeoutException as exc:
            raise EmailDeliveryError() from exc

        except (httpx.HTTPError, ValueError, ValidationError) as exc:
            raise EmailDeliveryError() from exc
