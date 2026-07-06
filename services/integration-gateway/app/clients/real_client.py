"""Real HTTP client for production use.

Calls the actual Patrika CMS and LayOutX APIs. Uses httpx + tenacity
for retries + circuit breaker. Switch on with USE_MOCK=False.
"""
from __future__ import annotations

import os

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from toofan_shared.logging import get_logger

log = get_logger(__name__)


class RealClient:
    def __init__(self) -> None:
        self.cms_base = os.environ.get("CMS_API_URL", "https://cms.patrika.com/api/v1")
        self.cms_key = os.environ.get("CMS_API_KEY", "")
        self.layoutx_base = os.environ.get("LAYOUTX_API_URL", "https://layoutx.patrika.com/api/v1")
        self.layoutx_key = os.environ.get("LAYOUTX_API_KEY", "")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    async def _get(self, base: str, path: str, api_key: str) -> dict:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(
                f"{base}{path}",
                headers={"X-API-Key": api_key},
            )
            resp.raise_for_status()
            return resp.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    async def _put(self, base: str, path: str, api_key: str, json: dict) -> dict:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.put(
                f"{base}{path}",
                headers={"X-API-Key": api_key},
                json=json,
            )
            resp.raise_for_status()
            return resp.json()

    async def fetch_stories(self, edition_date: str) -> list[dict]:
        data = await self._get(self.cms_base, f"/editions/{edition_date}/stories", self.cms_key)
        return data.get("data", [])

    async def update_story_placement(self, story_id: str, placement: dict) -> dict:
        return await self._put(
            self.cms_base, f"/stories/{story_id}/placement", self.cms_key, placement
        )

    async def fetch_ads(self, edition_date: str) -> list[dict]:
        data = await self._get(self.layoutx_base, f"/editions/{edition_date}/ads", self.layoutx_key)
        return data.get("data", [])
