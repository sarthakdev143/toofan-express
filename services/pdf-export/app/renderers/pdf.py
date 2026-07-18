"""PDF renderer using WeasyPrint + Ghostscript CMYK conversion pipeline.

Pipeline:
  1. Render HTML template -> RGB PDF (via WeasyPrint)
  2. Convert RGB -> CMYK using Ghostscript + ISO Coated v2 ICC profile
  3. Validate PDF/X-1a:2003 compliance using veraPDF
  4. Save to /tmp/toofan/exports/ and return path

For production-grade PDF/X-1a:2003 output, this would be replaced with
Paged.js + Puppeteer (Chromium) for tighter CSS Paged Media support.
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from jinja2 import Environment, FileSystemLoader, select_autoescape

from toofan_shared.logging import get_logger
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
        template = self.env.get_template("page.html.j2")
        html = template.render(
            page=page,
            components=page.components or [],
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

        # Stage 2: RGB -> CMYK conversion via Ghostscript
        try:
            await self._cmyk.convert(rgb_path, cmyk_path)
            final_path = cmyk_path
        except Exception as e:
            log.error("pdf.cmyk_failed", error=str(e), fallback=str(rgb_path))
            final_path = rgb_path  # Fall back to RGB if conversion fails

        # Stage 3: PDF/X-1a compliance check
        compliant, msg = await self._pdfx.check(final_path)
        if not compliant:
            log.warning("pdf.non_compliant", path=str(final_path), report=msg)
            # Still return the path - operator can decide whether to proceed

        log.info("pdf.rendered", page_id=str(page.id), path=str(final_path))
        return final_path
