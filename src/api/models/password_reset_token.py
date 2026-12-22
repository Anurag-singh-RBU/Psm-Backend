from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.models.base import Base
from api.models.mixins import CreatedAtMixin, PrimaryKeyMixin

if TYPE_CHECKING:
    from api.models.user import User


class PasswordResetToken(PrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "password_reset_tokens"

    __table_args__ = (
        CheckConstraint(
            "expires_at > created_at",
            name="expiry",
        ),
        CheckConstraint(
            "consumed_at IS NULL OR consumed_at >= created_at",
            name="consumed_at",
        ),
        Index(
            "ix_password_reset_tokens_user_id",
            "user_id",
        ),
        Index(
            "ix_password_reset_tokens_expires_at",
            "expires_at",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    token_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True,
    )

    expires_at: Mapped[datetime] = mapped_column(
        nullable=False,
    )

    consumed_at: Mapped[datetime | None] = mapped_column(
        nullable=True,
    )

    user: Mapped[User] = relationship(
        back_populates="password_reset_token",
    )
