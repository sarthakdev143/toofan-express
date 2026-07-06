"""PDF renderer using WeasyPrint + Ghostscript CMYK conversion pipeline.

Pipeline:
  1. Fetch story content from DB (so the PDF has real headlines/body text)
  2. Render HTML template -> RGB PDF (via WeasyPrint)
  3. Convert RGB -> CMYK using Ghostscript + ISO Coated v2 ICC profile (if available)
  4. Validate PDF/X-1a:2003 compliance using veraPDF (if available)
  5. Save to /tmp/toofan/exports/ and return path
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from jinja2 import Environment, FileSystemLoader, select_autoescape
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.logging import get_logger
from toofan_shared.models.story import Story
from app.preflight.cmyk import CmykConverter
from app.preflight.pdfx import PdfX1aChecker

if TYPE_CHECKING:
    from toofan_shared.models.page import Page

log = get_logger(__name__)

TEMPLATE_DIR = Path(__file__).parent / "templates"


class PdfRenderer:
    def __init__(self) -> None:
        self.env = Environment(
            loader=FileSystemLoader(str(TEMPLATE_DIR)),
            autoescape=select_autoescape(["html"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self._cmyk = CmykConverter()
        self._pdfx = PdfX1aChecker()

    async def render(self, page: "Page", report=None) -> Path:
        # Fetch real story content for each story component
        stories_by_id: dict[str, Story] = {}
        async for session in _get_session_iter():
            for comp in (page.components or []):
                if comp.component_type.value == "story" and comp.ref_id:
                    stmt = select(Story).where(Story.id == comp.ref_id)
                    result = await session.execute(stmt)
                    story = result.scalar_one_or_none()
                    if story:
                        stories_by_id[str(comp.id)] = story
            break  # only need one session iteration

        # Build component list with story content for the template
        template_components = []
        for comp in (page.components or []):
            story = stories_by_id.get(str(comp.id))
            template_components.append({
                "id": str(comp.id),
                "component_type": comp.component_type,
                "component_type_value": comp.component_type.value,
                "ref_id": str(comp.ref_id) if comp.ref_id else None,
                "x": comp.x, "y": comp.y,
                "width": comp.width, "height": comp.height,
                "z_index": comp.z_index,
                "style": comp.style or {},
                "story": story,
            })

        template = self.env.get_template("page.html.j2")
        html = template.render(
            page=page,
            components=template_components,
            trim_width_mm=580,
            trim_height_mm=380,
            bleed_mm=3,
            safety_margin_mm=10,
        )

        out_dir = Path("/tmp/toofan/exports")
        out_dir.mkdir(parents=True, exist_ok=True)
        rgb_path = out_dir / f"page_{page.id}_rgb.pdf"
        cmyk_path = out_dir / f"page_{page.id}_cmyk.pdf"

        # Stage 1: HTML -> RGB PDF via WeasyPrint
        try:
            from weasyprint import HTML
            HTML(string=html).write_pdf(str(rgb_path))
            log.info("pdf.rendered_rgb", page_id=str(page.id), path=str(rgb_path))
        except ImportError:
            log.warning("weasyprint.unavailable", msg="WeasyPrint not installed, saving HTML only")
            html_path = out_dir / f"page_{page.id}.html"
            html_path.write_text(html, encoding="utf-8")
            return html_path
        except Exception as e:
            log.error("pdf.weasyprint_failed", error=str(e))
            # Save the HTML for debugging
            html_path = out_dir / f"page_{page.id}_failed.html"
            html_path.write_text(html, encoding="utf-8")
            raise

        # Stage 2: RGB -> CMYK conversion via Ghostscript (optional, falls back gracefully)
        try:
            await self._cmyk.convert(rgb_path, cmyk_path)
            final_path = cmyk_path
        except Exception as e:
            log.warning("pdf.cmyk_skipped", error=str(e), fallback=str(rgb_path))
            final_path = rgb_path  # Fall back to RGB if conversion fails

        # Stage 3: PDF/X-1a compliance check (optional)
        compliant, msg = await self._pdfx.check(final_path)
        if not compliant:
            log.warning("pdf.non_compliant", path=str(final_path), report=msg[:200])

        log.info("pdf.rendered", page_id=str(page.id), path=str(final_path))
        return final_path


async def _get_session_iter():
    """Yield a single AsyncSession — exists so we can use `async for` to scope it."""
    async for session in get_session():
        yield session
