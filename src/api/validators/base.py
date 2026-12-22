from abc import ABC, abstractmethod

from api.schemas.media import ValidationResult


class ValidationBase(ABC):
    @abstractmethod
    def validate(self, file_data: bytes, content_type: str) -> ValidationResult:
        pass
