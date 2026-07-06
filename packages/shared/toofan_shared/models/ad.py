"""Advertisement model — synced from LayOutX via M9."""
from __future__ import annotations

import enum
import uuid
from datetime import date

from sqlalchemy import Boolean, Date, Enum, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID

from toofan_shared.db import Base
from toofan_shared.models._mixins import PortableUUID, UUIDPKMixin, TimestampMixin


class BookingStatus(str, enum.Enum):
    CONFIRMED = "confirmed"
    CHANGED = "changed"
    CANCELLED = "cancelled"


class Ad(UUIDPKMixin, TimestampMixin, Base):
    __tablename__ = "ads"

    external_id: Mapped[str | None] = mapped_column(String(64), unique=True, index=True)
    edition_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    page_number: Mapped[int] = mapped_column(Integer, nullable=False)
    zone: Mapped[str | None] = mapped_column(String(64))
    advertiser: Mapped[str | None] = mapped_column(String(128))
    # Geometry in points (matches LayOutX output)
    width: Mapped[float] = mapped_column(Float, nullable=False)
    height: Mapped[float] = mapped_column(Float, nullable=False)
    x: Mapped[float] = mapped_column(Float, default=0.0)
    y: Mapped[float] = mapped_column(Float, default=0.0)
    booking_status: Mapped[BookingStatus] = mapped_column(
        Enum(BookingStatus, name="booking_status"),
        default=BookingStatus.CONFIRMED,
        nullable=False,
    )
    is_classified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # Optional link to the page_component once placed
    page_id: Mapped[uuid.UUID | None] = mapped_column(
        PortableUUID(), ForeignKey("pages.id"), index=True
    )
    rotation_deg: Mapped[int] = mapped_column(Integer, default=0)

    def __repr__(self) -> str:
        return f"<Ad {self.advertiser!r} page={self.page_number} {self.width}x{self.height}>"
