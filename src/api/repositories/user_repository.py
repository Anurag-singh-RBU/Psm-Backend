from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import undefer

from api.core.constants import USERNAME_BATCH_SIZE
from api.models.constants import LoginMethod
from api.models.user import User


class UserRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, user_id: UUID) -> User | None:
        return await self.db.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        return await self.db.scalar(select(User).where(User.email == email))

    async def get_by_email_for_login(self, email: str) -> User | None:
        statement = select(User).options(undefer(User.password_hash)).where(User.email == email)
        return await self.db.scalar(statement)

    async def username_exists(self, username: str) -> bool:
        statement = select(User.id).where(User.username == username).limit(1)
        result = await self.db.execute(statement)

        return result.scalar_one_or_none() is not None

    async def get_usernames_batch(
        self, last_user_id: UUID | None, batch_size: int = USERNAME_BATCH_SIZE
    ) -> list[tuple[UUID, str]]:
        statement = select(User.id, User.username).order_by(User.id).limit(batch_size)

        if last_user_id is not None:
            statement = statement.where(User.id > last_user_id)

        result = await self.db.execute(statement)

        return list(result.tuples().all())

    async def email_exists(self, email: str) -> bool:
        statement = select(User.id).where(User.email == email).limit(1)
        result = await self.db.execute(statement)

        return result.scalar_one_or_none() is not None

    async def create(self, user: User) -> None:
        self.db.add(user)

    async def mark_email_verified(self, user_id: UUID) -> bool:
        statement = (
            update(User)
            .where(User.id == user_id, User.email_verified_at.is_(None))
            .values(email_verified_at=func.now())
            .returning(User.id)
        )

        return await self.db.scalar(statement) is not None

    async def record_login(self, user_id: UUID, method: LoginMethod) -> None:
        statement = (
            update(User)
            .where(User.id == user_id)
            .values(last_login_at=func.now(), last_login_method=method)
        )

        await self.db.execute(statement)
