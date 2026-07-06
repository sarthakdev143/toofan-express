"""Preflight validation endpoint."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.logging import get_logger
from toofan_shared.models.page import Page
from app.preflight.engine import PreflightEngine, PreflightError

router = APIRouter()
log = get_logger(__name__)


@router.post("/pages/{page_id}")
async def run_preflight(
    page_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
) -> dict:
    page = await session.get(Page, page_id)
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    engine = PreflightEngine()
    try:
        report = await engine.validate(page)
        return report.to_dict()
    except PreflightError as e:
        return {"page_id": str(page_id), "passed": False, "error": str(e)}
