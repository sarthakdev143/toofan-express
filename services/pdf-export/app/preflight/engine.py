"""Preflight validation engine.

Enforces the Physical Print Specification Sheet (PPSS) before any PDF
is generated. Hardcoded values match `infra/config/print-specs.env`.

Critical checks block PDF generation. Warning checks notify but allow.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from toofan_shared.exceptions import PreflightError
from toofan_shared.logging import get_logger

from app.preflight.checks import (
    BleedChecker,
    ColorChecker,
    FontChecker,
    ImageDpiChecker,
    PageSizeChecker,
    TransparencyChecker,
)

if TYPE_CHECKING:
    from toofan_shared.models.page import Page

log = get_logger(__name__)


@dataclass
class PreflightReport:
    page_id: str
    passed: bool = True
    critical_failures: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    checks_run: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "page_id": self.page_id,
            "passed": self.passed,
            "critical_failures": self.critical_failures,
            "warnings": self.warnings,
            "checks_run": self.checks_run,
        }


class PreflightEngine:
    """Runs all preflight checks in order. First critical failure aborts."""

    CRITICAL_CHECKS = [
        ("page_size", PageSizeChecker()),
        ("bleed", BleedChecker()),
        ("image_dpi", ImageDpiChecker()),
        ("fonts", FontChecker()),
        ("color_space", ColorChecker()),
        ("transparency", TransparencyChecker()),
    ]

    async def validate(self, page: "Page") -> PreflightReport:
        report = PreflightReport(page_id=str(page.id))

        for name, checker in self.CRITICAL_CHECKS:
            report.checks_run.append(name)
            try:
                result = await checker.check(page)
                if not result.passed:
                    if result.critical:
                        report.critical_failures.append(f"{name}: {result.message}")
                        report.passed = False
                        log.error("preflight.critical_failure", check=name, msg=result.message)
                        raise PreflightError(f"{name}: {result.message}")
                    else:
                        report.warnings.append(f"{name}: {result.message}")
                        log.warning("preflight.warning", check=name, msg=result.message)
            except Exception as e:
                log.exception("preflight.check_error", check=name)
                report.critical_failures.append(f"{name}: check error - {e}")
                report.passed = False
                raise PreflightError(f"{name}: {e}") from e

        log.info("preflight.complete", page_id=str(page.id), passed=report.passed, warnings=len(report.warnings))
        return report
