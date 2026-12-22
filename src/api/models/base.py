from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import DateTime, MetaData
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.orm import DeclarativeBase

from api.models.constants import NAMING_CONVENTION


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)

    type_annotation_map = {
        datetime: DateTime(timezone=True),
    }


def string_enum(enum_cls: type[PyEnum], *, name: str, length: int = 20):
    return SQLAlchemyEnum(
        enum_cls,
        name=name,
        native_enum=False,
        length=length,
        create_constraint=True,
        values_callable=lambda cls: [member.value for member in cls],
    )
