from typing import Self

from api.core.database import DbSessionDep


class UnitOfWork:
    def __init__(self, db: DbSessionDep) -> None:
        self.db = db

    async def __aenter__(self) -> Self:
        await self.db.begin()
        return self

    async def __aexit__(self, exc_type: type[BaseException] | None) -> None:
        if exc_type is not None:
            await self.db.rollback()
        else:
            await self.db.commit()
