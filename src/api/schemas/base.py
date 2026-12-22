from pydantic import BaseModel, ConfigDict
from pydantic_core import PydanticCustomError

from api.schemas.constants import ValidationMessage


class SchemaBase(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
    )


def strip_whitespace(value: object) -> object:
    return value.strip() if isinstance(value, str) else value


def lowercase(value: object) -> object:
    return value.lower() if isinstance(value, str) else value


def custom_error(message: ValidationMessage, **context: int) -> PydanticCustomError:
    return PydanticCustomError(
        message.name.lower(),
        message.value,
        context or None,
    )
