"""Edition model — a single day's publication for a city."""
from __future__ import annotations

import enum
import uuid
from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Enum, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from toofan_shared.db import Base
from toofan_shared.models._mixins import UUIDPKMixin, TimestampMixin

if TYPE_CHECKING:
    from toofan_shared.models.page import Page


class EditionStatus(str, enum.Enum):
    PLANNED = "planned"
    INTAKE = "intake"
    LAYOUT_IN_PROGRESS = "layout_in_progress"
    EDITORIAL_REVIEW = "editorial_review"
    FINALISED = "finalised"
    EXPORTED = "exported"
    DELIVERED = "delivered"
    PUBLISHED = "published"


class Edition(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "editions"
    __table_args__ = (
        UniqueConstraint("edition_date", "city", name="uq_edition_date_city"),
    )

    edition_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    city: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[EditionStatus] = mapped_column(
        Enum(EditionStatus, name="edition_status"),
        default=EditionStatus.PLANNED,
        nullable=False,
    )
    total_pages: Mapped[int] = mapped_column(default=0)

    pages: Mapped[list["Page"]] = relationship(back_populates="edition", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Edition {self.city} {self.edition_date} [{self.status.value}]>"
