"""Unit tests for the CMS and LayOutX transformers."""
from __future__ import annotations

from app.transformers.cms import transform_cms_story, transform_placement_to_cms
from app.transformers.layoutx import transform_layoutx_ad
from toofan_shared.models.ad import BookingStatus
from toofan_shared.models.story import Priority, DeckType


def test_transform_cms_story_maps_all_fields():
    cms_story = {
        "story_id": "CMS-001",
        "headline": "Test",
        "byline": "Reporter",
        "content": "Body text.",
        "summary": "Summary.",
        "category": "POLITICS",
        "priority": "BREAKING",
        "word_count": 500,
        "images": [
            {"image_id": "IMG-1", "url": "https://x/y.jpg", "is_primary": True}
        ],
        "placement_metadata": {"deck_type": "LEAD_STORY", "preferred_page": 1},
    }
    result = transform_cms_story(cms_story)
    assert result["external_id"] == "CMS-001"
    assert result["category"] == "politics"
    assert result["priority"] == Priority.BREAKING
    assert result["deck_type"] == DeckType.LEAD_STORY
    assert result["preferred_page"] == 1
    assert len(result["images"]) == 1
    assert result["images"][0]["is_primary"] is True


def test_transform_unknown_priority_defaults_to_standard():
    result = transform_cms_story({"story_id": "x", "headline": "h", "byline": "b", "content": "c", "category": "x", "priority": "UNKNOWN"})
    assert result["priority"] == Priority.STANDARD


def test_transform_placement_to_cms_payload():
    internal = {
        "edition_date": "2026-07-30",
        "page_number": 5,
        "x": 120.5,
        "y": 360.7,
        "width": 300.0,
        "height": 400.0,
        "order": 3,
    }
    cms_payload = transform_placement_to_cms(internal)
    assert cms_payload["edition_date"] == "2026-07-30"
    assert cms_payload["page_number"] == 5
    assert cms_payload["x_position"] == 120
    assert cms_payload["y_position"] == 361


def test_transform_layoutx_ad():
    ad = {
        "ad_id": "AD-001",
        "page_number": 1,
        "zone": "TOP_RIGHT",
        "width": 180,
        "height": 250,
        "x_offset": 395,
        "y_offset": 36,
        "booking_status": "CONFIRMED",
        "advertiser": "Tata Motors",
        "is_classified": False,
    }
    result = transform_layoutx_ad(ad)
    assert result["external_id"] == "AD-001"
    assert result["x"] == 395.0
    assert result["y"] == 36.0
    assert result["booking_status"] == BookingStatus.CONFIRMED
