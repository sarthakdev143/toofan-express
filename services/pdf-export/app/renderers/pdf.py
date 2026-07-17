"""PDF renderer using WeasyPrint.

Renders an HTML template to a print-ready PDF. The HTML uses CSS @page
rules to set trim size, bleed, and crop marks.

For production-grade PDF/X-1a:2003 output, this would be replaced with
Paged.js + Puppeteer (Chromium) for tighter CSS Paged Media support.
WeasyPrint is used here as a Python-only fallback.
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from jinja2 import Environment, FileSystemLoader, select_autoescape

from toofan_shared.logging import get_logger

if TYPE_CHECKING:
    from toofan_shared.models.page import Page
    from app.preflight.engine import PreflightReport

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

    async def render(self, page: "Page", report) -> Path:
        template = self.env.get_template("page.html.j2")
        html = template.render(
            page=page,
            components=page.components or [],
            trim_width_mm=580,
            trim_height_mm=380,
            bleed_mm=3,
            safety_margin_mm=10,
        )

        # Lazy import to avoid loading WeasyPrint on every request
        try:
            from weasyprint import HTML
        except ImportError:
            log.warning("weasyprint.unavailable", msg="WeasyPrint not installed, saving HTML only")
            out_html = Path(f"/tmp/toofan/exports/page_{page.id}.html")
            out_html.parent.mkdir(parents=True, exist_ok=True)
            out_html.write_text(html, encoding="utf-8")
            return out_html

        out_path = Path(f"/tmp/toofan/exports/page_{page.id}.pdf")
        out_path.parent.mkdir(parents=True, exist_ok=True)

        HTML(string=html).write_pdf(str(out_path))
        log.info("pdf.rendered", page_id=str(page.id), path=str(out_path))
        return out_path
