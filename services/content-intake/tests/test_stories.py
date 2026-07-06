"""Tests for the story CRUD endpoints."""
from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_create_story(client):
    resp = await client.post("/api/v1/stories", json={
        "headline": "Test headline",
        "byline": "Reporter",
        "content": "This is the body of the story with at least ten words in it.",
        "category": "politics",
        "priority": "standard",
    })
    assert resp.status_code == 201
    body = resp.json()
    assert body["headline"] == "Test headline"
    assert body["status"] == "draft"
    assert body["word_count"] >= 10
    assert body["score"] == 0


@pytest.mark.asyncio
async def test_submit_story(client):
    create = await client.post("/api/v1/stories", json={
        "headline": "Submit me",
        "byline": "Reporter",
        "content": "Body of the story.",
        "category": "sports",
        "priority": "breaking",
    })
    story_id = create.json()["id"]

    resp = await client.post(f"/api/v1/stories/{story_id}/submit")
    assert resp.status_code == 200
    assert resp.json()["status"] == "submitted"
    assert resp.json()["published_at"] is not None


@pytest.mark.asyncio
async def test_list_stories_filter(client):
    await client.post("/api/v1/stories", json={
        "headline": "Sports A",
        "byline": "R",
        "content": "Body.",
        "category": "sports",
    })
    await client.post("/api/v1/stories", json={
        "headline": "Politics B",
        "byline": "R",
        "content": "Body.",
        "category": "politics",
    })
    resp = await client.get("/api/v1/stories", params={"category": "sports"})
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["headline"] == "Sports A"


@pytest.mark.asyncio
async def test_update_story(client):
    create = await client.post("/api/v1/stories", json={
        "headline": "Original",
        "byline": "R",
        "content": "Body.",
        "category": "news",
    })
    story_id = create.json()["id"]
    resp = await client.patch(f"/api/v1/stories/{story_id}", json={
        "headline": "Updated headline",
        "score": 80,
    })
    assert resp.status_code == 200
    assert resp.json()["headline"] == "Updated headline"
    assert resp.json()["score"] == 80
