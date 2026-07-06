"""Tests for hotfolder delivery with retry logic."""
from __future__ import annotations

import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock

import pytest

from app.services.hotfolder import HotfolderService


@pytest.mark.asyncio
async def test_successful_delivery(tmp_path):
    src = tmp_path / "source.pdf"
    src.write_bytes(b"%PDF-1.4 test")
    hotfolder = tmp_path / "hotfolder"

    svc = HotfolderService(hotfolder_path=str(hotfolder))
    result = await svc.deliver(src, "Delhi_2026-07-30_P1.pdf")

    assert result["delivered"] is True
    assert result["attempts"] == 1
    assert (hotfolder / "Delhi_2026-07-30_P1.pdf").exists()


@pytest.mark.asyncio
async def test_retry_on_failure(tmp_path):
    src = tmp_path / "source.pdf"
    src.write_bytes(b"%PDF-1.4 test")
    hotfolder = tmp_path / "hotfolder"

    svc = HotfolderService(hotfolder_path=str(hotfolder))

    # Mock _copy to fail twice then succeed
    call_count = {"n": 0}
    original_copy = svc._copy

    async def failing_copy(s, d):
        call_count["n"] += 1
        if call_count["n"] < 3:
            raise OSError("Network unreachable")
        await original_copy(s, d)

    svc._copy = failing_copy

    # Speed up backoff for tests
    with patch("app.services.hotfolder.PrintSpec.HOTFOLDER_RETRY_BACKOFF", [0, 0, 0]):
        result = await svc.deliver(src, "test.pdf")

    assert result["delivered"] is True
    assert result["attempts"] == 3


@pytest.mark.asyncio
async def test_all_retries_fail(tmp_path):
    src = tmp_path / "source.pdf"
    src.write_bytes(b"%PDF-1.4 test")

    svc = HotfolderService(hotfolder_path="/nonexistent/path/that/does/not/exist")

    with patch("app.services.hotfolder.PrintSpec.HOTFOLDER_RETRY_BACKOFF", [0, 0, 0]):
        with pytest.raises(RuntimeError, match="Failed to deliver"):
            await svc.deliver(src, "test.pdf")
