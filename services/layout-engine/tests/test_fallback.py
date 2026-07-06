"""Unit tests for the fallback heuristic solver."""
from __future__ import annotations

import uuid
from unittest.mock import MagicMock

from app.solver.fallback import FallbackHeuristic
from toofan_shared.models.page import ComponentType, Page
from toofan_shared.schemas.page import LayoutRequest


def _make_component(comp_type=ComponentType.STORY, x=0, y=0, w=200, h=300):
    return MagicMock(
        id=uuid.uuid4(),
        component_type=comp_type,
        x=x, y=y, width=w, height=h,
        z_index=0,
    )


def _make_request():
    return LayoutRequest(
        page_id=uuid.uuid4(),
        trim_width_pt=1644.1,
        trim_height_pt=1077.2,
        bleed_pt=8.5,
        safety_margin_pt=28.35,
        column_count=6,
        gutter_pt=18.0,
        solver_timeout_ms=5000,
    )


def test_empty_page_solves_trivially():
    page = MagicMock(components=[])
    solver = FallbackHeuristic()
    result = solver.solve(page, _make_request())
    assert result.solver_status == "ok"
    assert result.placements == []


def test_ad_placed_at_fixed_position():
    ad = _make_component(ComponentType.AD, x=395, y=36, w=180, h=250)
    page = MagicMock(components=[ad])
    result = FallbackHeuristic().solve(page, _make_request())
    assert result.solver_status == "fallback"
    assert len(result.placements) == 1
    p = result.placements[0]
    assert p.x == 395
    assert p.y == 36


def test_two_stories_do_not_overlap():
    s1 = _make_component(ComponentType.STORY, w=300, h=400)
    s2 = _make_component(ComponentType.STORY, w=300, h=400)
    page = MagicMock(components=[s1, s2])
    result = FallbackHeuristic().solve(page, _make_request())
    assert len(result.placements) == 2
    p1, p2 = result.placements
    # Either horizontally or vertically separated
    assert (p1.x + p1.width <= p2.x or
            p2.x + p2.width <= p1.x or
            p1.y + p1.height <= p2.y or
            p2.y + p2.height <= p1.y)


def test_solver_completes_under_500ms():
    import time
    components = [_make_component(ComponentType.STORY, w=200, h=300) for _ in range(20)]
    page = MagicMock(components=components)
    start = time.perf_counter()
    result = FallbackHeuristic().solve(page, _make_request())
    elapsed_ms = (time.perf_counter() - start) * 1000
    assert elapsed_ms < 500, f"Took {elapsed_ms}ms"
    assert len(result.placements) > 0
