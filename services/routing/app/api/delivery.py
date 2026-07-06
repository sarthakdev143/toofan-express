"""Hotfolder delivery endpoints."""
from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from app.services.hotfolder import HotfolderService
from app.preflight.config import PrintSpec

router = APIRouter()
log = get_logger(__name__)


class DeliveryRequest(BaseModel):
    pdf_path: str
    edition_name: str
    edition_date: str  # YYYY-MM-DD
    page_number: int = Field(ge=1)


class DeliveryResponse(BaseModel):
    delivered: bool
    hotfolder_path: str
    file_name: str
    attempts: int


@router.post("/hotfolder", response_model=DeliveryResponse)
async def deliver_to_hotfolder(payload: DeliveryRequest) -> DeliveryResponse:
    src = Path(payload.pdf_path)
    if not src.exists():
        raise HTTPException(status_code=404, detail=f"PDF not found: {payload.pdf_path}")

    file_name = PrintSpec.FILE_NAME_TEMPLATE.format(
        edition_name=payload.edition_name,
        date=payload.edition_date,
        page_number=payload.page_number,
    )

    svc = HotfolderService()
    result = await svc.deliver(src, file_name)

    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.HOTFOLDER_DELIVERED,
        payload={
            "file_name": file_name,
            "hotfolder_path": result["hotfolder_path"],
            "attempts": result["attempts"],
            "edition": payload.edition_name,
            "page_number": payload.page_number,
        },
        source="routing",
    ))
    log.info("hotfolder.delivered", file=file_name, attempts=result["attempts"])
    return DeliveryResponse(
        delivered=True,
        hotfolder_path=result["hotfolder_path"],
        file_name=file_name,
        attempts=result["attempts"],
    )
