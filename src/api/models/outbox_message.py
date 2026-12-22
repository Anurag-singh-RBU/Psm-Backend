from datetime import datetime
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    Index,
    Integer,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from api.models.base import Base
from api.models.mixins import CreatedAtMixin, PrimaryKeyMixin


class OutboxMessage(PrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "outbox_messages"

    __table_args__ = (
        CheckConstraint(
            "attempt_count >= 0",
            name="attempt_count",
        ),
        CheckConstraint(
            "processed_at IS NULL OR processed_at >= created_at",
            name="processed_at",
        ),
        Index(
            "ix_outbox_messages_pending_available_at",
            "available_at",
            postgresql_where=text("processed_at IS NULL"),
        ),
    )

    event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    payload: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    idempotency_key: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    available_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=text("now()"),
    )

    processed_at: Mapped[datetime | None] = mapped_column(
        nullable=True,
    )

    attempt_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("0"),
    )

    last_error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    locked_at: Mapped[datetime | None] = mapped_column(
        nullable=True,
    )
