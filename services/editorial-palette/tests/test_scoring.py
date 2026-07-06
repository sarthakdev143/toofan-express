"""Unit tests for the scoring rules engine."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from app.services.scoring import ScoringService
from toofan_shared.models.story import Priority, Story, StoryStatus


def _make_story(**overrides) -> Story:
    defaults = dict(
        headline="x",
        byline="r",
        content="word " * 300,
        category="politics",
        priority=Priority.STANDARD,
        status=StoryStatus.SUBMITTED,
        word_count=300,
        published_at=datetime.now(timezone.utc),
        images=[],
    )
    defaults.update(overrides)
    s = Story(**defaults)
    # Bypass ORM image relationship for unit tests
    s.images = overrides.get("images", [])
    return s


def test_breaking_priority_scores_high():
    service = ScoringService()
    story = _make_story(priority=Priority.BREAKING)
    score = service.score(story)
    assert score >= 70  # 40 (priority) + 25 (recency) + 20 (wc) + 5 (category)


def test_filler_scores_low():
    service = ScoringService()
    story = _make_story(priority=Priority.FILLER)
    score = service.score(story)
    assert score < 50


def test_old_story_decays_to_zero_recency():
    service = ScoringService()
    old = datetime.now(timezone.utc) - timedelta(hours=48)
    story = _make_story(published_at=old)
    score = service.score(story)
    # Should lose the 25 recency points but keep priority + wc + category
    assert 30 <= score <= 40


def test_short_story_gets_partial_word_score():
    service = ScoringService()
    story = _make_story(word_count=100, content="word " * 100)
    score = service.score(story)
    # 10 priority + 25 recency + 10 (partial wc) + 5 category = ~50
    assert 40 <= score <= 60


def test_primary_image_adds_bonus():
    service = ScoringService()
    img = MagicMock(is_primary=True)
    story_no_img = _make_story()
    story_with_img = _make_story(images=[img])
    score_no = service.score(story_no_img)
    score_with = service.score(story_with_img)
    assert score_with == score_no + 10


def test_non_submitted_story_scores_zero():
    service = ScoringService()
    story = _make_story(status=StoryStatus.DRAFT)
    assert service.score(story) == 0
