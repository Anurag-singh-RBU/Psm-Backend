from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.models.base import Base
from api.models.mixins import CreatedAtMixin, PrimaryKeyMixin

if TYPE_CHECKING:
    from api.models.user import User


class EmailVerificationToken(PrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "email_verification_tokens"

    __table_args__ = (
        UniqueConstraint("user_id"),
        CheckConstraint(
            "expires_at > last_sent_at",
            name="expiry",
        ),
        CheckConstraint(
            "consumed_at IS NULL OR consumed_at >= last_sent_at",
            name="consumed_at",
        ),
        CheckConstraint(
            "failed_attempts BETWEEN 0 AND 4",
            name="failed_attempts",
        ),
        Index(
            "ix_email_verification_tokens_expires_at",
            "expires_at",
        ),
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    otp_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    expires_at: Mapped[datetime] = mapped_column(
        nullable=False,
    )

    last_sent_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=text("now()"),
    )

    consumed_at: Mapped[datetime | None] = mapped_column(
        nullable=True,
    )

    failed_attempts: Mapped[int] = mapped_column(
        nullable=False,
        server_default=text("0"),
    )

    user: Mapped[User] = relationship(
        back_populates="email_verification_token",
    )
