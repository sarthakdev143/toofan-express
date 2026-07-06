"""Base client interface for external systems.

Both Mock and Real clients implement this interface, allowing seamless
switching via the USE_MOCK env var.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class ExternalClient(ABC):
    @abstractmethod
    async def fetch_stories(self, edition_date: str) -> list[dict]: ...

    @abstractmethod
    async def update_story_placement(self, story_id: str, placement: dict) -> dict: ...

    @abstractmethod
    async def fetch_ads(self, edition_date: str) -> list[dict]: ...
