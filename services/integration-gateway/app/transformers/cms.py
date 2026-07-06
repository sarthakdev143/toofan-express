"""CMS -> Toofan Express internal model transformers.

Pure functions that map the assumed CMS schema (docs/api-contract.md)
to internal Pydantic models. When the real CMS schema is validated,
ONLY these functions need to change.
"""
from __future__ import annotations

from toofan_shared.logging import get_logger
from toofan_shared.models.story import Priority, DeckType, StoryStatus

log = get_logger(__name__)


PRIORITY_MAP = {
    "BREAKING": Priority.BREAKING,
    "URGENT": Priority.URGENT,
    "STANDARD": Priority.STANDARD,
    "FILLER": Priority.FILLER,
}

DECK_TYPE_MAP = {
    "LEAD_STORY": DeckType.LEAD_STORY,
    "SECOND_LEAD": DeckType.SECOND_LEAD,
    "FLYER": DeckType.FLYER,
    "ANCHOR": DeckType.ANCHOR,
    "SINGLE_COLUMN": DeckType.SINGLE_COLUMN,
}


def transform_cms_story(cms_story: dict) -> dict:
    """Map a CMS story object to internal Story fields."""
    placement = cms_story.get("placement_metadata") or {}
    return {
        "external_id": cms_story.get("story_id"),
        "headline": cms_story.get("headline", ""),
        "byline": cms_story.get("byline", ""),
        "content": cms_story.get("content", ""),
        "summary": cms_story.get("summary"),
        "category": (cms_story.get("category") or "").lower(),
        "priority": PRIORITY_MAP.get(cms_story.get("priority"), Priority.STANDARD),
        "word_count": cms_story.get("word_count", 0),
        "published_at": cms_story.get("published_at"),
        "deck_type": DECK_TYPE_MAP.get(placement.get("deck_type")),
        "preferred_page": placement.get("preferred_page"),
        "images": [
            {
                "image_id": img.get("image_id"),
                "url": img.get("url"),
                "caption": img.get("caption"),
                "width": img.get("width"),
                "height": img.get("height"),
                "is_primary": img.get("is_primary", False),
            }
            for img in cms_story.get("images", [])
        ],
    }


def transform_placement_to_cms(internal_placement: dict) -> dict:
    """Map internal placement to CMS PUT payload (reverse sync)."""
    return {
        "edition_date": internal_placement["edition_date"],
        "page_number": internal_placement["page_number"],
        "x_position": int(internal_placement["x"]),
        "y_position": int(internal_placement["y"]),
        "width": int(internal_placement["width"]),
        "height": int(internal_placement["height"]),
        "order": internal_placement.get("order", 1),
    }
