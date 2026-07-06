"""Unit tests for the preflight validation engine."""
from __future__ import annotations

import uuid
from unittest.mock import MagicMock

import pytest

from app.preflight.engine import PreflightEngine
from app.preflight.checks import FontChecker, ColorChecker, TransparencyChecker


def _make_component(comp_type="story", style=None):
    return MagicMock(
        id=uuid.uuid4(),
        component_type=MagicMock(value=comp_type),
        x=100, y=100, width=200, height=300,
        z_index=0,
        style=style or {},
        ref_id=uuid.uuid4(),
    )


def _make_page(components):
    page = MagicMock()
    page.id = uuid.uuid4()
    page.components = components
    return page


@pytest.mark.asyncio
async def test_empty_page_fails_preflight():
    page = _make_page([])
    engine = PreflightEngine()
    from toofan_shared.exceptions import PreflightError
    with pytest.raises(PreflightError):
        await engine.validate(page)


@pytest.mark.asyncio
async def test_valid_page_passes():
    comp = _make_component("story", style={"font_family": "Times New Roman"})
    page = _make_page([comp])
    engine = PreflightEngine()
    report = await engine.validate(page)
    assert report.passed is True


@pytest.mark.asyncio
async def test_banned_font_fails():
    comp = _make_component("story", style={"font_family": "Comic Sans"})
    page = _make_page([comp])
    engine = PreflightEngine()
    from toofan_shared.exceptions import PreflightError
    with pytest.raises(PreflightError):
        await engine.validate(page)


@pytest.mark.asyncio
async def test_rgb_color_fails():
    comp = _make_component("story", style={"color": "rgb(255, 0, 0)"})
    page = _make_page([comp])
    engine = PreflightEngine()
    from toofan_shared.exceptions import PreflightError
    with pytest.raises(PreflightError):
        await engine.validate(page)


@pytest.mark.asyncio
async def test_transparency_fails():
    comp = _make_component("story", style={"opacity": 0.5})
    page = _make_page([comp])
    engine = PreflightEngine()
    from toofan_shared.exceptions import PreflightError
    with pytest.raises(PreflightError):
        await engine.validate(page)


@pytest.mark.asyncio
async def test_low_dpi_image_fails():
    comp = _make_component("image", style={"dpi": 150})
    page = _make_page([comp])
    engine = PreflightEngine()
    from toofan_shared.exceptions import PreflightError
    with pytest.raises(PreflightError):
        await engine.validate(page)


def test_font_checker_banned_list():
    import asyncio
    checker = FontChecker()
    page = _make_page([_make_component("story", style={"font_family": "Papyrus"})])
    result = asyncio.get_event_loop().run_until_complete(checker.check(page))
    assert result.passed is False
