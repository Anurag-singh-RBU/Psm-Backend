from typing import Annotated

from fastapi import Depends

from api.core.database import DbSessionDep
from api.core.unit_of_work import UnitOfWork


def get_unit_of_work(db: DbSessionDep) -> UnitOfWork:
    return UnitOfWork(db)


UoW = Annotated[UnitOfWork, Depends(get_unit_of_work)]
