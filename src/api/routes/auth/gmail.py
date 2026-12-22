from fastapi import APIRouter, status
from fastapi.responses import RedirectResponse

from api.routes.constants import APIRouteName, APIRoutePath, APIRoutePrefix, APIRouteTag
from api.schemas.auth import GmailOAuthCallbackSchema, GmailOAuthTokenSchema
from api.services.dependencies import EmailServiceDep

router = APIRouter(prefix=APIRoutePrefix.GMAIL, tags=[APIRouteTag.GMAIL])


@router.get(
    path=APIRoutePath.GMAIL_CONNECT,
    name=APIRouteName.GMAIL_CONNECT,
    response_class=RedirectResponse,
)
async def connect_gmail(email_service: EmailServiceDep) -> RedirectResponse:
    authorization_url = await email_service.get_authorization_url()

    return RedirectResponse(url=authorization_url, status_code=status.HTTP_302_FOUND)


@router.get(path=APIRoutePath.GMAIL_CALLBACK, name=APIRouteName.GMAIL_CALLBACK)
async def gmail_callback(
    callback: GmailOAuthCallbackSchema, email_service: EmailServiceDep
) -> GmailOAuthTokenSchema:
    return await email_service.handle_oauth_callback(callback)
