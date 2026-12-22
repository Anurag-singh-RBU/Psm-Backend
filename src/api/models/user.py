from datetime import datetime

from sqlalchemy import CheckConstraint, Index, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.models.auth_identity import AuthIdentity
from api.models.auth_session import AuthSession
from api.models.base import Base, string_enum
from api.models.constants import LoginMethod
from api.models.email_verification_token import EmailVerificationToken
from api.models.mixins import PrimaryKeyMixin, TimestampMixin
from api.models.password_reset_token import PasswordResetToken


class User(PrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint("char_length(email) < 321", name="email_length"),
        CheckConstraint("username ~ '^[a-z0-9_]{3,30}$'", name="username_format"),
        Index(
            "ix_users_email_lower",
            text("lower(email)"),
            unique=True,
        ),
        Index(
            "ix_users_username_lower",
            text("lower(username)"),
            unique=True,
        ),
    )

    avatar_key: Mapped[str | None] = mapped_column(
        String(512),
        nullable=True,
    )

    email: Mapped[str] = mapped_column(String(320), nullable=False)

    username: Mapped[str] = mapped_column(String(30), nullable=False)

    first_name: Mapped[str] = mapped_column(String(100))

    last_name: Mapped[str] = mapped_column(String(100))

    password_hash: Mapped[str | None] = mapped_column(Text, deferred=True)

    email_verified_at: Mapped[datetime | None]

    last_login_at: Mapped[datetime | None]

    password_changed_at: Mapped[datetime | None]

    last_login_method: Mapped[LoginMethod | None] = mapped_column(
        string_enum(LoginMethod, name="login_method"),
        nullable=True,
    )

    auth_identities: Mapped[list[AuthIdentity]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    auth_session: Mapped[AuthSession | None] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    email_verification_token: Mapped[EmailVerificationToken | None] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    password_reset_token: Mapped[PasswordResetToken | None] = relationship(
        back_populates="user", cascade="all, delete-orphan", passive_deletes=True
    )
