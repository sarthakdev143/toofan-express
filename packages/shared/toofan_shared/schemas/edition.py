"""Edition DTOs."""
from __future__ import annotations

import uuid
from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field

from toofan_shared.models.edition import EditionStatus


class EditionCreate(BaseModel):
    edition_date: date
    city: str = Field(min_length=1, max_length=64)
    total_pages: int = Field(default=0, ge=0)


class EditionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    edition_date: date
    city: str
    status: EditionStatus
    total_pages: int
    created_at: datetime
    updated_at: datetime
