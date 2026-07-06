"""PDF and Quark export endpoints."""
from __future__ import annotations

import uuid
from datetime import date
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from toofan_shared.db import get_session
from toofan_shared.events import Event, Topics, get_event_bus
from toofan_shared.logging import get_logger
from toofan_shared.models.page import Page, PageStatus
from app.preflight.engine import PreflightEngine, PreflightError
from app.renderers.pdf import PdfRenderer
from app.renderers.quark import QuarkXmlRenderer
from app.renderers.newspaper import get_newspaper_renderer

router = APIRouter()
log = get_logger(__name__)


async def _get_page_with_components(session: AsyncSession, page_id: uuid.UUID) -> Page | None:
    stmt = select(Page).options(selectinload(Page.components)).where(Page.id == page_id)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


@router.post("/pages/{page_id}/pdf")
async def export_pdf(
    page_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> dict:
    page = await _get_page_with_components(session, page_id)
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


@router.get("/pages/{page_id}/pdf/file")
async def serve_pdf(page_id: uuid.UUID) -> FileResponse:
    """Serve the generated PDF file for download/preview."""
    # Find the PDF (RGB or CMYK)
    out_dir = Path("/tmp/toofan/exports")
    candidates = [
        out_dir / f"page_{page_id}_cmyk.pdf",
        out_dir / f"page_{page_id}_rgb.pdf",
    ]
    for p in candidates:
        if p.exists():
            return FileResponse(
                path=str(p),
                media_type="application/pdf",
                filename=f"toofan_page_{page_id}.pdf",
                headers={"Content-Disposition": f'inline; filename="toofan_page_{page_id}.pdf"'},
            )
    raise HTTPException(status_code=404, detail="PDF not generated yet. Call POST /pages/{page_id}/pdf first.")


@router.post("/pages/{page_id}/quark")
async def export_quark(
    page_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> dict:
    page = await _get_page_with_components(session, page_id)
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


# ============================================================
# FULL NEWSPAPER GENERATION (multi-page, realistic layout)
# ============================================================

class NewspaperRequest(BaseModel):
    city: str = Field(default="Jaipur")
    num_pages: int = Field(default=6, ge=2, le=20)
    edition_date: date | None = None


@router.post("/newspaper")
async def generate_full_newspaper(payload: NewspaperRequest) -> dict:
    """Generate a full multi-page newspaper PDF with realistic layout.

    This endpoint bypasses the page/component model and generates a complete
    newspaper directly from the news content database. The output is a
    print-ready PDF with:
      - Front page masthead + lead story + side stories + ads
      - Section pages (National, Business, Sports, City, World, Politics)
      - 6-column grid with dense multi-column text
      - Multiple stories per page (4-6)
      - Photos, captions, bylines, datelines
      - Page folios and section headers
    """
    renderer = get_newspaper_renderer()
    try:
        pdf_path = renderer.render_newspaper(
            city=payload.city,
            edition_date=payload.edition_date,
            num_pages=payload.num_pages,
        )
    except Exception as e:
        log.exception("newspaper.generation_failed")
        raise HTTPException(status_code=500, detail=f"Generation failed: {e}")

    bus = get_event_bus()
    await bus.publish(Event(
        topic=Topics.PDF_EXPORTED,
        payload={"pdf_path": str(pdf_path), "type": "full_newspaper", "city": payload.city},
        source="pdf-export",
    ))
    log.info("newspaper.generated", city=payload.city, pages=payload.num_pages, path=str(pdf_path))
    return {
        "status": "ok",
        "pdf_path": str(pdf_path),
        "city": payload.city,
        "pages": payload.num_pages,
    }


@router.get("/newspaper/file")
async def serve_newspaper(
    city: str = Query(default="Jaipur"),
    edition_date: date = Query(default_factory=date.today),
) -> FileResponse:
    """Serve the most recently generated newspaper PDF for the given city/date."""
    out_dir = Path("/tmp/toofan/newspaper")
    candidates = sorted(out_dir.glob(f"newspaper_{city}_{edition_date.isoformat()}.pdf"), reverse=True)
    if not candidates:
        raise HTTPException(status_code=404, detail="No newspaper generated yet. Call POST /newspaper first.")
    pdf = candidates[0]
    return FileResponse(
        path=str(pdf),
        media_type="application/pdf",
        filename=f"toofan_newspaper_{city}_{edition_date.isoformat()}.pdf",
        headers={"Content-Disposition": f'inline; filename="toofan_newspaper_{city}_{edition_date.isoformat()}.pdf"'},
    )
