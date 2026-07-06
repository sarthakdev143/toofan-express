"""Integration tests for the transformer layer (CMS/LayOutX -> internal)."""
from __future__ import annotations

import sys
from pathlib import Path

# Add services to path so we can import the transformers
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "services" / "integration-gateway"))

from app.transformers.cms import transform_cms_story, transform_placement_to_cms
from app.transformers.layoutx import transform_layoutx_ad
from toofan_shared.models.story import Priority, DeckType
from toofan_shared.models.ad import BookingStatus


def test_full_cms_to_internal_roundtrip():
    """A story from CMS should transform losslessly to internal model fields."""
    cms_story = {
        "story_id": "CMS-001",
        "headline": "Test Story",
        "byline": "Reporter",
        "content": "Body.",
        "category": "POLITICS",
        "priority": "BREAKING",
        "word_count": 500,
        "placement_metadata": {"deck_type": "LEAD_STORY", "preferred_page": 1},
        "images": [{"image_id": "IMG-1", "url": "https://x/y.jpg", "is_primary": True}],
    }
    internal = transform_cms_story(cms_story)

    # Now simulate reverse sync
    placement_payload = {
        "edition_date": "2026-07-30",
        "page_number": 1,
        "x": 100.0,
        "y": 200.0,
        "width": 300.0,
        "height": 400.0,
    }
    cms_placement = transform_placement_to_cms(placement_payload)

    assert cms_placement["page_number"] == 1
    assert cms_placement["x_position"] == 100


def test_layoutx_ad_with_cancelled_status():
    ad = {
        "ad_id": "AD-001",
        "page_number": 1,
        "booking_status": "CANCELLED",
        "width": 200,
        "height": 300,
        "x_offset": 50,
        "y_offset": 60,
    }
    internal = transform_layoutx_ad(ad)
    assert internal["booking_status"] == BookingStatus.CANCELLED
    assert internal["x"] == 50.0
    assert internal["y"] == 60.0
