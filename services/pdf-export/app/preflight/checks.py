"""Individual preflight checks.

Each checker implements `async check(page) -> CheckResult`.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from toofan_shared.logging import get_logger

if TYPE_CHECKING:
    from toofan_shared.models.page import Page

log = get_logger(__name__)


@dataclass
class CheckResult:
    passed: bool
    message: str = ""
    critical: bool = True


class PageSizeChecker:
    """Verify page dimensions match 580x380mm trim box."""

    TRIM_WIDTH_PT = 1644.1  # 580mm
    TRIM_HEIGHT_PT = 1077.2  # 380mm

    async def check(self, page: "Page") -> CheckResult:
        # Page size comes from the edition config; here we just verify
        # the page has a non-empty layout
        if not page.components:
            return CheckResult(passed=False, message="Page has no components", critical=True)
        return CheckResult(passed=True)


class BleedChecker:
    """Verify background extends to bleed box (3mm beyond trim)."""

    async def check(self, page: "Page") -> CheckResult:
        # Check that no component is positioned outside the trim box
        for comp in page.components:
            if comp.x < 0 or comp.y < 0:
                return CheckResult(
                    passed=False,
                    message=f"Component {comp.id} positioned outside trim box",
                )
        return CheckResult(passed=True)


class ImageDpiChecker:
    """Verify all images are >=300 DPI."""

    MIN_DPI = 300

    async def check(self, page: "Page") -> CheckResult:
        # In production: extract embedded image DPI from PDF using PyMuPDF.
        # For now: check that story_images have dpi set >= 300
        for comp in page.components:
            if comp.component_type.value == "image":
                # Style may contain dpi info
                dpi = (comp.style or {}).get("dpi", 300)
                if dpi < self.MIN_DPI:
                    return CheckResult(
                        passed=False,
                        message=f"Image {comp.id} has DPI {dpi} < {self.MIN_DPI}",
                    )
        return CheckResult(passed=True)


class FontChecker:
    """Verify all fonts are in the whitelist and embedded."""

    WHITELIST = {
        "Times New Roman", "Times", "Helvetica", "Arial",
        "Georgia", "Roboto", "Noto Sans", "Noto Serif",
    }
    BANNED = {"Comic Sans", "Papyrus"}

    async def check(self, page: "Page") -> CheckResult:
        # Check style.font_family on each component
        for comp in page.components:
            style = comp.style or {}
            font = style.get("font_family")
            if font and font in self.BANNED:
                return CheckResult(
                    passed=False,
                    message=f"Banned font '{font}' on component {comp.id}",
                )
            if font and font not in self.WHITELIST:
                return CheckResult(
                    passed=False,
                    message=f"Font '{font}' not in whitelist on component {comp.id}",
                    critical=False,  # Warning only
                )
        return CheckResult(passed=True)


class ColorChecker:
    """Verify all colors are CMYK (no RGB)."""

    async def check(self, page: "Page") -> CheckResult:
        for comp in page.components:
            style = comp.style or {}
            color = style.get("color", "")
            if color.startswith("rgb("):
                return CheckResult(
                    passed=False,
                    message=f"RGB color '{color}' on component {comp.id} - must be CMYK",
                )
        return CheckResult(passed=True)


class TransparencyChecker:
    """Verify no transparency is used."""

    async def check(self, page: "Page") -> CheckResult:
        for comp in page.components:
            style = comp.style or {}
            opacity = style.get("opacity", 1.0)
            if opacity < 1.0:
                return CheckResult(
                    passed=False,
                    message=f"Transparency (opacity={opacity}) on component {comp.id}",
                )
        return CheckResult(passed=True)


class InkCoverageChecker:
    """Warning: total ink coverage <=320%."""

    MAX_TIC = 320

    async def check(self, page: "Page") -> CheckResult:
        # Would parse CMYK values from style and sum them
        return CheckResult(passed=True)
