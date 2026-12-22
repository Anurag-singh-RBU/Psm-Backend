from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.models.base import Base
from api.models.mixins import CreatedAtMixin, PrimaryKeyMixin

if TYPE_CHECKING:
    from api.models.user import User


class AuthSession(PrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "auth_sessions"

    __table_args__ = (
        UniqueConstraint("user_id"),
        CheckConstraint(
            "expires_at > created_at",
            name="expiry",
        ),
        Index("ix_auth_sessions_expires_at", "expires_at"),
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    refresh_token_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    expires_at: Mapped[datetime] = mapped_column(
        nullable=False,
    )

    user: Mapped[User] = relationship(
        back_populates="auth_session",
    )
