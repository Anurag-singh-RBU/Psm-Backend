from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from api.models.auth_identity import AuthIdentity
from api.models.constants import IdentityProvider


class AuthIdentityRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_provider_and_subject(
        self, provider: IdentityProvider, provider_subject: str
    ) -> AuthIdentity | None:

        statement = (
            select(AuthIdentity)
            .options(joinedload(AuthIdentity.user))
            .where(
                AuthIdentity.provider == provider, AuthIdentity.provider_subject == provider_subject
            )
        )

        return await self.db.scalar(statement)

    async def create(self, identity: AuthIdentity) -> AuthIdentity:

        self.db.add(identity)

        return identity
