"""Quark XML renderer using Jinja2 templates.

Generates a .tag XML file that QuarkXPress can import. The template
encodes absolute coordinates in points, font properties, image paths,
and box types (text vs picture).
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from jinja2 import Environment, FileSystemLoader, select_autoescape

from toofan_shared.config import get_settings
from toofan_shared.logging import get_logger

if TYPE_CHECKING:
    from toofan_shared.models.page import Page

log = get_logger(__name__)

TEMPLATE_DIR = Path(__file__).parent / "templates"


class QuarkXmlRenderer:
    def __init__(self) -> None:
        self.env = Environment(
            loader=FileSystemLoader(str(TEMPLATE_DIR)),
            autoescape=select_autoescape(["xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    async def render(self, page: "Page") -> Path:
        template = self.env.get_template("page.tag.j2")
        xml = template.render(
            page=page,
            components=page.components or [],
            trim_width_pt=1644.1,
            trim_height_pt=1077.2,
        )

        output_dir = Path("/tmp/toofan/exports")
        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / f"page_{page.id}.tag"
        out_path.write_text(xml, encoding="utf-8")

        log.info("quark.rendered", page_id=str(page.id), path=str(out_path), size=len(xml))
        return out_path
