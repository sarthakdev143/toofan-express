"""PDF and Quark export endpoints."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from toofan_shared.models.page import Page, PageStatus
from app.preflight.engine import PreflightEngine, PreflightError
from app.renderers.pdf import PdfRenderer
from app.renderers.quark import QuarkXmlRenderer

router = APIRouter()
log = get_logger(__name__)


@router.post("/pages/{page_id}/pdf")
async def export_pdf(
    page_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> dict:
    page = await session.get(Page, page_id)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    if page.status != PageStatus.FINALISED:
        raise HTTPException(status_code=409, detail="Page must be FINALISED before export")

    # Run preflight before generating PDF
    engine = PreflightEngine()
    try:
        report = await engine.validate(page)
    except PreflightError as e:
        await _emit_preflight_failed(page_id, str(e))
        raise HTTPException(status_code=422, detail=str(e))

    renderer = PdfRenderer()
    pdf_path = await renderer.render(page, report)

    page.status = PageStatus.EXPORTED
    await session.flush()

    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.PDF_EXPORTED,
        payload={"page_id": str(page.id), "pdf_path": str(pdf_path)},
        source="pdf-export",
    ))
    log.info("pdf.exported", page_id=str(page.id), path=str(pdf_path))
    return {"status": "ok", "pdf_path": str(pdf_path), "preflight_report": report.to_dict()}


@router.post("/pages/{page_id}/quark")
async def export_quark(
    page_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> dict:
    page = await session.get(Page, page_id)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    if page.status not in (PageStatus.FINALISED, PageStatus.EXPORTED):
        raise HTTPException(status_code=409, detail="Page must be FINALISED or EXPORTED")

    renderer = QuarkXmlRenderer()
    xml_path = await renderer.render(page)

    log.info("quark.exported", page_id=str(page.id), path=str(xml_path))
    return {"status": "ok", "quark_xml_path": str(xml_path)}


async def _emit_preflight_failed(page_id: uuid.UUID, error: str) -> None:
    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.PREFLIGHT_FAILED,
        payload={"page_id": str(page_id), "error": error},
        source="pdf-export",
    ))
