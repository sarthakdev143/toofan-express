"""Digital publishing dispatcher.

Routes finalised editions to multiple digital channels:
  - patrika.com website (REST API)
  - e-paper reader (S3 + CloudFront)
  - Facebook Instant Articles
  - Twitter/X card
  - WhatsApp Status (via WhatsApp Business API)

Each target is independent - failure of one doesn't block others.
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any

import httpx

from toofan_shared.logging import get_logger

log = get_logger(__name__)


@dataclass
class PublishResult:
    target: str
    success: bool
    url: str | None = None
    error: str | None = None


class DigitalPublisher:
    """Dispatches edition to multiple digital targets in parallel."""

    TARGETS = {
        "website": "https://api.patrika.com/v1/editions/publish",
        "epaper": "https://epaper-api.patrika.com/v1/upload",
        "facebook": "https://graph.facebook.com/v1/instant_articles",
        "twitter": "https://api.twitter.com/2/tweets",
    }

    async def publish_all(
        self,
        edition_id: str,
        targets: list[str],
        timeout_seconds: float = 30.0,
    ) -> list[PublishResult]:
        tasks = [self._publish_one(edition_id, t, timeout_seconds) for t in targets]
        results = await asyncio.gather(*tasks, return_exceptions=False)
        return results

    async def _publish_one(
        self, edition_id: str, target: str, timeout: float
    ) -> PublishResult:
        url = self.TARGETS.get(target)
        if not url:
            return PublishResult(target=target, success=False, error=f"Unknown target: {target}")

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(url, json={"edition_id": edition_id})
                if resp.status_code < 300:
                    body = resp.json()
                    return PublishResult(
                        target=target,
                        success=True,
                        url=body.get("url"),
                    )
                return PublishResult(
                    target=target,
                    success=False,
                    error=f"HTTP {resp.status_code}: {resp.text[:200]}",
                )
        except httpx.TimeoutException:
            log.warning("digital.timeout", target=target, edition=edition_id)
            return PublishResult(target=target, success=False, error="Timeout")
        except Exception as e:
            log.exception("digital.error", target=target)
            return PublishResult(target=target, success=False, error=str(e))
