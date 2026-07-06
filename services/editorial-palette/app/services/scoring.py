"""Priority scoring rules engine.

Computes a 0–100 score for a story based on:
  - Priority enum (breaking=40, urgent=25, standard=10, filler=5)
  - Recency (more recent = higher score, decays over 24h)
  - Word count (sweet spot 200–800 words)
  - Has primary image (+10)
  - Editor override (manual multiplier)

Scores are recomputed on every state change and exposed via the palette API.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta

from toofan_shared.logging import get_logger
from toofan_shared.models.story import Priority, Story, StoryStatus

log = get_logger(__name__)


PRIORITY_BASE: dict[Priority, int] = {
    Priority.BREAKING: 40,
    Priority.URGENT: 25,
    Priority.STANDARD: 10,
    Priority.FILLER: 5,
}


class ScoringService:
    """Stateless scoring service. Easy to unit test."""

    def score(self, story: Story) -> int:
        if story.status not in (StoryStatus.SUBMITTED, StoryStatus.APPROVED):
            return 0

        components: list[int] = []

        # 1. Priority base
        components.append(PRIORITY_BASE.get(story.priority, 10))

        # 2. Recency — full marks if <2h old, decays linearly to 0 at 24h
        if story.published_at:
            # Handle both tz-aware and tz-naive datetimes (SQLite returns naive)
            pub = story.published_at
            if pub.tzinfo is None:
                pub = pub.replace(tzinfo=timezone.utc)
            age = datetime.now(timezone.utc) - pub
            if age < timedelta(hours=2):
                recency = 25
            elif age < timedelta(hours=24):
                recency = int(25 * (1 - age.total_seconds() / (24 * 3600)))
            else:
                recency = 0
            components.append(recency)
        else:
            components.append(0)

        # 3. Word count sweet spot
        wc = story.word_count
        if 200 <= wc <= 800:
            components.append(20)
        elif wc < 200:
            components.append(int(20 * wc / 200))
        else:
            components.append(max(0, 20 - (wc - 800) // 100))

        # 4. Primary image bonus
        has_primary = any(img.is_primary for img in story.images)
        if has_primary:
            components.append(10)

        # 5. Category boost (politics, business, breaking news)
        if story.category.lower() in {"politics", "business", "crime", "national"}:
            components.append(5)

        raw = sum(components)
        score = max(0, min(100, raw))
        log.debug("story.scored", story_id=str(story.id), components=components, total=score)
        return score
