from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.models.base import Base, string_enum
from api.models.constants import IdentityProvider
from api.models.mixins import CreatedAtMixin, PrimaryKeyMixin

if TYPE_CHECKING:
    from api.models.user import User


class AuthIdentity(PrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "auth_identities"

    __table_args__ = (
        UniqueConstraint("provider", "provider_subject"),
        Index("ix_auth_identities_user_id", "user_id"),
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    provider: Mapped[IdentityProvider] = mapped_column(
        string_enum(IdentityProvider, name="identity_provider"),
        nullable=False,
    )

    provider_subject: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    user: Mapped[User] = relationship(
        back_populates="auth_identities",
    )
