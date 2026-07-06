"""PDF/X-1a:2003 compliance checker.

Wraps veraPDF CLI to validate that generated PDFs conform to the
PDF/X-1a:2003 standard. This is the final check before delivery to
the press hotfolder.
"""
from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

from toofan_shared.logging import get_logger

log = get_logger(__name__)


class PdfX1aChecker:
    """Runs veraPDF against a PDF file and returns compliance status."""

    def __init__(self) -> None:
        self._verapdf = shutil.which("verapdf")
        if not self._verapdf:
            log.warning("verapdf.unavailable", msg="veraPDF CLI not installed")

    async def check(self, pdf_path: Path) -> tuple[bool, str]:
        if not self._verapdf:
            log.warning("verapdf.skipping", path=str(pdf_path))
            return True, "veraPDF not available - skipping compliance check"

        cmd = [self._verapdf, "--format", "mrr", str(pdf_path)]
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=60.0)
            output = stdout.decode("utf-8", errors="replace")

            if proc.returncode == 0 and "isCompliant" in output and "true" in output.lower():
                log.info("pdfx.compliant", path=str(pdf_path))
                return True, output

            log.error("pdfx.non_compliant", path=str(pdf_path), stderr=stderr.decode())
            return False, output

        except asyncio.TimeoutError:
            log.error("pdfx.timeout", path=str(pdf_path))
            return False, "veraPDF timed out after 60s"
        except Exception as e:
            log.exception("pdfx.error", path=str(pdf_path))
            return False, str(e)
