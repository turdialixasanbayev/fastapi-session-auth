from datetime import datetime, timezone

from typing import TYPE_CHECKING

from sqlalchemy import String, DateTime
from sqlalchemy.orm import mapped_column, Mapped, relationship

from ..database.base import Base

if TYPE_CHECKING: # safe circular import
    from .session import Session


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    username: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    password: Mapped[str] = mapped_column(String(256), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    sessions: Mapped[list["Session"]] = relationship(
        "Session",
        back_populates="user",
        cascade="all, delete-orphan",
    )
