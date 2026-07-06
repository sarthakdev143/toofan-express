"""Hotfolder delivery service with retry + backoff."""
from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from toofan_shared.logging import get_logger
from app.preflight.config import PrintSpec

log = get_logger(__name__)


class HotfolderService:
    """Delivers PDFs to the CTP/GMG hotfolder with retry + backoff."""

    def __init__(self, hotfolder_path: str | None = None):
        self.hotfolder_path = hotfolder_path or PrintSpec.HOTFOLDER_PATH

    @retry(
        reraise=True,
        stop=stop_after_attempt(PrintSpec.HOTFOLDER_RETRY_COUNT),
        wait=wait_exponential(multiplier=1, min=1, max=4),
        retry=retry_if_exception_type((OSError, ConnectionError)),
    )
    async def _copy(self, src: Path, dest: Path) -> None:
        """Copy file with retry. SMB mounts can be flaky."""
        await asyncio.to_thread(shutil.copy2, str(src), str(dest))
        log.debug("hotfolder.copied", src=str(src), dest=str(dest))

    async def deliver(self, src: Path, file_name: str) -> dict:
        dest_dir = Path(self.hotfolder_path)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / file_name

        attempts = 0
        last_error: Exception | None = None
        for backoff in PrintSpec.HOTFOLDER_RETRY_BACKOFF:
            attempts += 1
            try:
                await self._copy(src, dest)
                log.info("hotfolder.delivered", dest=str(dest), attempts=attempts)
                return {
                    "delivered": True,
                    "hotfolder_path": str(dest),
                    "attempts": attempts,
                }
            except Exception as e:
                last_error = e
                log.warning("hotfolder.retry", attempt=attempts, error=str(e), backoff=backoff)
                await asyncio.sleep(backoff)

        log.error("hotfolder.failed", src=str(src), attempts=attempts, error=str(last_error))
        raise RuntimeError(f"Failed to deliver {src} after {attempts} attempts: {last_error}")
