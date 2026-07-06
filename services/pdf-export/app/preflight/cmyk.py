"""Ghostscript wrapper for RGB -> CMYK conversion.

If preflight detects RGB objects in a PDF, this module converts them
to CMYK using Ghostscript with the ISO Coated v2 300% (ECI) ICC profile.
"""
from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

from toofan_shared.logging import get_logger

log = get_logger(__name__)


class CmykConverter:
    def __init__(self, icc_profile_path: str = "/usr/share/color/icc/ISOcoated_v2_300_eci.icc") -> None:
        self.icc_profile = icc_profile_path
        self._gs = shutil.which("gs")
        if not self._gs:
            log.warning("ghostscript.unavailable", msg="gs CLI not installed")

    async def convert(self, input_pdf: Path, output_pdf: Path) -> Path:
        if not self._gs:
            log.warning("cmyk.skipping", msg="Ghostscript not installed")
            return input_pdf

        cmd = [
            self._gs,
            "-dSAFER", "-dBATCH", "-dNOPAUSE",
            "-sDEVICE=pdfwrite",
            "-sColorConversionStrategy=CMYK",
            f"-sOutputICCProfile={self.icc_profile}",
            "-dOverrideICC",
            "-dProcessColorModel=/DeviceCMYK",
            f"-sOutputFile={output_pdf}",
            str(input_pdf),
        ]

        log.info("cmyk.converting", input=str(input_pdf), output=str(output_pdf))
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=120.0)

        if proc.returncode != 0:
            log.error("cmyk.failed", stderr=stderr.decode())
            raise RuntimeError(f"Ghostscript CMYK conversion failed: {stderr.decode()}")

        log.info("cmyk.converted", path=str(output_pdf), size=output_pdf.stat().st_size)
        return output_pdf
