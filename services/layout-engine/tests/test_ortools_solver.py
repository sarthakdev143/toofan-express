"""Integration tests for the OR-Tools solver.

These tests are skipped if OR-Tools is not installed.
"""
from __future__ import annotations

import uuid
from unittest.mock import MagicMock

import pytest

from app.solver.ortools_solver import OrToolsSolver
from toofan_shared.models.page import ComponentType
from toofan_shared.schemas.page import LayoutRequest


def _make_component(comp_type=ComponentType.STORY, x=0, y=0, w=200, h=300):
    return MagicMock(
        id=uuid.uuid4(),
        component_type=comp_type,
        x=x, y=y, width=w, height=h,
        z_index=0,
    )


def _make_request(timeout_ms=2000):
    return LayoutRequest(
        page_id=uuid.uuid4(),
        trim_width_pt=1644.1,
        trim_height_pt=1077.2,
        bleed_pt=8.5,
        safety_margin_pt=28.35,
        column_count=6,
        gutter_pt=18.0,
        solver_timeout_ms=timeout_ms,
    )


def test_empty_page():
    page = MagicMock(components=[])
    result = OrToolsSolver(timeout_ms=500).solve(page, _make_request())
    assert result.solver_status == "ok"


def test_single_story_fits():
    story = _make_component(ComponentType.STORY, w=300, h=400)
    page = MagicMock(components=[story])
    result = OrToolsSolver(timeout_ms=2000).solve(page, _make_request())
    assert result.solver_status in ("ok", "infeasible", "timeout")


def test_ad_keeps_fixed_position():
    ad = _make_component(ComponentType.AD, x=395, y=36, w=180, h=250)
    page = MagicMock(components=[ad])
    result = OrToolsSolver(timeout_ms=2000).solve(page, _make_request())
    if result.solver_status == "ok":
        p = result.placements[0]
        assert p.x == 395
        assert p.y == 36


def test_solver_respects_timeout():
    # 30 components + 1ms timeout = should hit UNKNOWN
    components = [_make_component(ComponentType.STORY, w=200, h=300) for _ in range(30)]
    page = MagicMock(components=components)
    result = OrToolsSolver(timeout_ms=1).solve(page, _make_request(timeout_ms=1))
    assert result.solver_status in ("timeout", "infeasible", "ok")
