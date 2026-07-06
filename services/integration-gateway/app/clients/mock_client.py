"""Mock client - returns realistic dummy data for development.

Conforms to the assumed CMS + LayOutX schemas in docs/api-contract.md.
When real APIs become available, set USE_MOCK=False to switch to the
Real client (which uses the same transformers).
"""
from __future__ import annotations

from datetime import datetime, timezone

from toofan_shared.logging import get_logger

log = get_logger(__name__)


STORIES_DB = [
    {
        "story_id": "CMS-ST-1001",
        "headline": "Rajasthan's New Solar Policy Attracts 5000 Crore Investment",
        "byline": "Priya Sharma",
        "content": "In a landmark decision, the Rajasthan government today unveiled a comprehensive solar energy policy aimed at making the state a renewable energy hub. The policy offers incentives for both large-scale solar parks and rooftop installations.",
        "summary": "The new policy aims to increase renewable capacity to 50GW by 2030.",
        "category": "BUSINESS",
        "priority": "BREAKING",
        "word_count": 780,
        "published_at": datetime.now(timezone.utc).isoformat(),
        "images": [
            {
                "image_id": "IMG-101",
                "url": "https://cdn.patrika.com/media/solar_plant.jpg",
                "caption": "Solar park in Jodhpur district.",
                "width": 1600, "height": 900,
                "is_primary": True,
            }
        ],
        "tags": ["solar", "investment", "renewable"],
        "placement_metadata": {"deck_type": "LEAD_STORY", "preferred_page": 1},
    },
    {
        "story_id": "CMS-ST-1002",
        "headline": "Jaipur Metro Phase 2 Construction Begins Next Month",
        "byline": "Rajesh Kumar",
        "content": "The Jaipur Metro Rail Corporation announced that construction on Phase 2 will commence next month, connecting Sitapura to the airport via a 23km elevated corridor.",
        "summary": "Phase 2 will add 23km of elevated track with 18 stations.",
        "category": "CITY",
        "priority": "URGENT",
        "word_count": 520,
        "published_at": datetime.now(timezone.utc).isoformat(),
        "images": [],
        "tags": ["metro", "jaipur", "infrastructure"],
        "placement_metadata": {"deck_type": "SECOND_LEAD", "preferred_page": 1},
    },
    {
        "story_id": "CMS-ST-1003",
        "headline": "India Wins Test Series Against Australia 2-1",
        "byline": "Anil Mehta",
        "content": "India clinched a historic Test series victory against Australia at the Gabba, winning the decider by 3 wickets in a thrilling finish.",
        "summary": "Historic win at the Gabba - India's first Test series win in Australia.",
        "category": "SPORTS",
        "priority": "STANDARD",
        "word_count": 650,
        "published_at": datetime.now(timezone.utc).isoformat(),
        "images": [
            {
                "image_id": "IMG-201",
                "url": "https://cdn.patrika.com/media/cricket.jpg",
                "caption": "Indian team celebrates after the win.",
                "width": 1920, "height": 1080,
                "is_primary": True,
            }
        ],
        "tags": ["cricket", "india", "australia"],
        "placement_metadata": {"deck_type": "ANCHOR", "preferred_page": 12},
    },
]


ADS_DB = [
    {
        "ad_id": "LAYOUTX-AD-001",
        "page_number": 1,
        "zone": "TOP_RIGHT",
        "width": 180, "height": 250,
        "x_offset": 395, "y_offset": 36,
        "booking_status": "CONFIRMED",
        "advertiser": "Tata Motors",
        "is_classified": False,
    },
    {
        "ad_id": "LAYOUTX-AD-002",
        "page_number": 1,
        "zone": "BOTTOM_FULL",
        "width": 523, "height": 100,
        "x_offset": 36, "y_offset": 970,
        "booking_status": "CONFIRMED",
        "advertiser": "Reliance Digital",
        "is_classified": False,
    },
    {
        "ad_id": "LAYOUTX-AD-003",
        "page_number": 3,
        "zone": "FULL_PAGE",
        "width": 523, "height": 770,
        "x_offset": 36, "y_offset": 36,
        "booking_status": "CONFIRMED",
        "advertiser": "Jewellers Association",
        "is_classified": False,
    },
]


class MockClient:
    """In-memory mock that returns the same dummy data on every call."""

    async def fetch_stories(self, edition_date: str) -> list[dict]:
        log.info("mock.fetch_stories", edition_date=edition_date, count=len(STORIES_DB))
        return STORIES_DB

    async def update_story_placement(self, story_id: str, placement: dict) -> dict:
        log.info("mock.update_story_placement", story_id=story_id, placement=placement)
        return {"status": "success", "message": "Placement updated (mock)"}

    async def fetch_ads(self, edition_date: str) -> list[dict]:
        log.info("mock.fetch_ads", edition_date=edition_date, count=len(ADS_DB))
        return ADS_DB
