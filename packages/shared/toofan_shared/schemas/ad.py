"""Ad DTO."""
from __future__ import annotations

import uuid
from datetime import date
from pydantic import BaseModel, ConfigDict

from toofan_shared.models.ad import BookingStatus


class AdOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    external_id: str | None
    edition_date: date
    page_number: int
    zone: str | None
    advertiser: str | None
    width: float
    height: float
    x: float
    y: float
    booking_status: BookingStatus
    is_classified: bool
