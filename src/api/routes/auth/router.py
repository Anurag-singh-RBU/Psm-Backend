from fastapi import APIRouter

from api.routes.auth import gmail
from api.routes.constants import APIRoutePrefix

router = APIRouter(prefix=APIRoutePrefix.AUTH)
router.include_router(gmail.router)
