"""Newspaper generation orchestrator endpoint.

Single endpoint that runs the entire pipeline:
  1. Fetch stories from integration-gateway (mock CMS)
  2. Submit them to content-intake
  3. Score them via editorial-palette
  4. Create an edition + page
  5. Place stories as page components
  6. Run layout solver
  7. Finalise the page
  8. Run preflight + generate PDF
  9. Return the PDF path

This is the "one-click newspaper" endpoint that the frontend dashboard calls.
"""
from __future__ import annotations

import uuid
from datetime import date, datetime, timezone
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from toofan_shared.logging import get_logger

router = APIRouter()
log = get_logger(__name__)

# Service URLs (in-cluster DNS in prod, localhost in dev)
SERVICE_URLS = {
    "content-intake": "http://localhost:8001",
    "editorial-palette": "http://localhost:8002",
    "layout-engine": "http://localhost:8003",
    "page-editor": "http://localhost:8004",
    "pdf-export": "http://localhost:8005",
    "integration-gateway": "http://localhost:8009",
}


class GenerateRequest(BaseModel):
    city: str = "Jaipur"
    page_count: int = 1
    # If empty, fetches mock stories from integration-gateway
    custom_stories: list[dict] = []


class GenerateResponse(BaseModel):
    status: str
    edition_id: str
    page_id: str
    pdf_path: str
    stories_submitted: int
    solver_status: str
    preflight_passed: bool
    steps: list[dict]


@router.post("/generate-newspaper", response_model=GenerateResponse)
async def generate_newspaper(payload: GenerateRequest) -> GenerateResponse:
    """Run the full pipeline end-to-end and return the PDF path."""
    steps: list[dict] = []
    today = date.today().isoformat()

    async with httpx.AsyncClient(timeout=30.0) as client:
        # Step 1: Get stories (from mock CMS or custom)
        if payload.custom_stories:
            raw_stories = payload.custom_stories
        else:
            resp = await client.get(
                f"{SERVICE_URLS['integration-gateway']}/api/v1/cms/editions/{today}/stories"
            )
            resp.raise_for_status()
            raw_stories = resp.json().get("data", [])

        steps.append({"step": "fetch_stories", "count": len(raw_stories), "status": "ok"})
        log.info("generate.fetch_stories", count=len(raw_stories))

        if not raw_stories:
            raise HTTPException(status_code=400, detail="No stories available to publish")

        # Step 2: Submit stories to content-intake
        submitted: list[dict] = []
        for s in raw_stories:
            story_payload = {
                "headline": s.get("headline", "Untitled"),
                "byline": s.get("byline", "Staff Reporter"),
                "content": s.get("content", ""),
                "summary": s.get("summary"),
                "category": (s.get("category") or "news").lower(),
                "priority": (s.get("priority") or "standard").lower(),
                "external_id": s.get("external_id") or s.get("story_id"),
                "deck_type": s.get("deck_type"),
                "preferred_page": s.get("preferred_page"),
            }
            resp = await client.post(
                f"{SERVICE_URLS['content-intake']}/api/v1/stories",
                json=story_payload,
            )
            if resp.status_code == 201:
                story = resp.json()
                # Submit it
                resp2 = await client.post(
                    f"{SERVICE_URLS['content-intake']}/api/v1/stories/{story['id']}/submit"
                )
                if resp2.status_code == 200:
                    submitted.append(resp2.json())
            elif resp.status_code == 422:
                # Story already exists (external_id conflict) - fetch it from palette
                log.info("generate.story_exists", external_id=story_payload.get("external_id"))
        # If no new stories were submitted, fetch all from palette (existing ones)
        if not submitted:
            resp = await client.get(f"{SERVICE_URLS['editorial-palette']}/api/v1/palette/stories")
            if resp.status_code == 200:
                submitted = resp.json()
        steps.append({"step": "submit_stories", "count": len(submitted), "status": "ok"})

        # Step 3: Score the stories via editorial-palette
        scored: list[dict] = []
        for s in submitted:
            resp = await client.post(
                f"{SERVICE_URLS['editorial-palette']}/api/v1/palette/stories/{s['id']}/score"
            )
            if resp.status_code == 200:
                scored.append(resp.json())
        # Sort by score descending
        scored.sort(key=lambda x: x.get("score", 0), reverse=True)
        steps.append({"step": "score_stories", "count": len(scored), "status": "ok"})

        # Step 4: Create edition + page (via page-editor API)
        # We need to create an edition first - use direct DB access via a helper
        edition_id, page_id = await _create_edition_and_page(
            city=payload.city,
            page_count=payload.page_count,
            stories=scored,
        )
        steps.append({"step": "create_edition_page", "edition_id": edition_id, "page_id": page_id, "status": "ok"})

        # Step 5: Run layout solver
        resp = await client.post(
            f"{SERVICE_URLS['layout-engine']}/api/v1/layout/solve",
            json={"page_id": page_id, "solver_timeout_ms": 3000},
        )
        solver_status = "unknown"
        if resp.status_code == 200:
            solver_result = resp.json()
            solver_status = solver_result.get("solver_status", "unknown")
        steps.append({"step": "layout_solve", "status": solver_status})

        # Step 6: Finalise the page
        resp = await client.post(
            f"{SERVICE_URLS['page-editor']}/api/v1/pages/{page_id}/finalise"
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Finalise failed: {resp.text}")
        steps.append({"step": "finalise_page", "status": "ok"})

        # Step 7: Generate PDF
        resp = await client.post(
            f"{SERVICE_URLS['pdf-export']}/api/v1/export/pages/{page_id}/pdf"
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=500, detail=f"PDF export failed: {resp.text}")
        export_result = resp.json()
        pdf_path = export_result.get("pdf_path", "")
        preflight_passed = export_result.get("preflight_report", {}).get("passed", False)
        steps.append({"step": "export_pdf", "pdf_path": pdf_path, "preflight_passed": preflight_passed, "status": "ok"})

    log.info("generate.complete", edition_id=edition_id, page_id=page_id, pdf=pdf_path)
    return GenerateResponse(
        status="ok",
        edition_id=edition_id,
        page_id=page_id,
        pdf_path=pdf_path,
        stories_submitted=len(submitted),
        solver_status=solver_status,
        preflight_passed=preflight_passed,
        steps=steps,
    )


async def _create_edition_and_page(city: str, page_count: int, stories: list[dict]) -> tuple[str, str]:
    """Create edition + page directly in the DB (since we don't have a public endpoint for this).

    If an edition already exists for today + city, reuse it.
    """
    import sys
    sys.path.insert(0, "/home/z/my-project/toofan-express/packages/shared")

    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
    from sqlalchemy.orm import selectinload

    from toofan_shared.models.edition import Edition, EditionStatus
    from toofan_shared.models.page import Page, PageComponent, PageStatus, ComponentType
    from toofan_shared.models.story import Story

    db_url = "sqlite+aiosqlite:////tmp/toofan-dev.db"
    engine = create_async_engine(db_url, echo=False)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    async with factory() as session:
        # Reuse existing edition for today + city if it exists
        stmt = select(Edition).where(Edition.edition_date == date.today(), Edition.city == city)
        existing = (await session.execute(stmt)).scalar_one_or_none()
        if existing:
            edition = existing
        else:
            edition = Edition(
                edition_date=date.today(),
                city=city,
                status=EditionStatus.INTAKE,
                total_pages=page_count,
            )
            session.add(edition)
            await session.flush()

        page = Page(
            edition_id=edition.id,
            page_number=1,
            status=PageStatus.EMPTY,
        )
        session.add(page)
        await session.flush()

        # Place up to 3 stories on the page
        placements = [
            (60, 60, 700, 500),     # top-left lead
            (800, 60, 700, 500),    # top-right second lead
            (60, 600, 1440, 400),   # bottom full width
        ]
        for idx, (story_dict, (x, y, w, h)) in enumerate(zip(stories[:3], placements)):
            story_uuid = uuid.UUID(story_dict["id"])
            stmt = select(Story).where(Story.id == story_uuid)
            story_obj = (await session.execute(stmt)).scalar_one()
            comp = PageComponent(
                page_id=page.id,
                component_type=ComponentType.STORY,
                ref_id=story_obj.id,
                x=x, y=y, width=w, height=h,
                z_index=idx,
                style={
                    "font_family": "Times New Roman",
                    "font_size": 10,
                    "color": "cmyk(0,0,0,100)",
                    "headline_font": "Helvetica",
                    "headline_size": 24,
                    "dpi": 300,
                },
            )
            session.add(comp)

        await session.commit()
        eid, pid = str(edition.id), str(page.id)

    await engine.dispose()
    return eid, pid
