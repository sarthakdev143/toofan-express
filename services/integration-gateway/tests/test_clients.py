"""Tests for Mock + Real client switching."""
from __future__ import annotations

import os
from unittest.mock import AsyncMock, patch

import pytest

from app.clients.factory import get_client
from app.clients.mock_client import MockClient


@pytest.mark.asyncio
async def test_mock_client_returns_dummy_stories():
    client = MockClient()
    stories = await client.fetch_stories("2026-07-30")
    assert isinstance(stories, list)
    assert len(stories) > 0
    assert all("story_id" in s for s in stories)


@pytest.mark.asyncio
async def test_mock_client_returns_dummy_ads():
    client = MockClient()
    ads = await client.fetch_ads("2026-07-30")
    assert isinstance(ads, list)
    assert len(ads) > 0
    assert all("ad_id" in a for a in ads)


@pytest.mark.asyncio
async def test_mock_client_update_placement():
    client = MockClient()
    result = await client.update_story_placement("CMS-001", {"page_number": 1})
    assert result["status"] == "success"


def test_factory_returns_mock_by_default():
    os.environ.pop("USE_MOCK", None)
    client = get_client()
    assert isinstance(client, MockClient)


def test_factory_returns_real_when_disabled():
    os.environ["USE_MOCK"] = "false"
    try:
        from app.clients.real_client import RealClient
        client = get_client()
        assert isinstance(client, RealClient)
    finally:
        os.environ["USE_MOCK"] = "true"
