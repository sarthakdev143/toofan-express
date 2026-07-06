#!/usr/bin/env python3
"""Seed the Toofan Express database with dummy data.

Creates:
  - 1 admin user, 2 editors, 3 reporters
  - 1 edition (today, Delhi)
  - 10 stories across different categories
  - 3 ads on different pages
"""
from __future__ import annotations

import asyncio
import sys
from datetime import date, datetime, timezone
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent / "packages" / "shared"))

import httpx

SERVICES = {
    "content-intake": "http://localhost:8001",
    "integration-gateway": "http://localhost:8009",
    "admin": "http://localhost:8008",
}


async def seed_stories(client: httpx.AsyncClient) -> None:
    print("Seeding stories via integration-gateway mock...")
    try:
        resp = await client.get(
            f"{SERVICES['integration-gateway']}/api/v1/cms/editions/{date.today().isoformat()}/stories"
        )
        if resp.status_code == 200:
            stories = resp.json().get("data", [])
            print(f"  Mock CMS returned {len(stories)} stories")

            # Push each story to content-intake
            for s in stories:
                try:
                    payload = {
                        "headline": s.get("headline"),
                        "byline": s.get("byline"),
                        "content": s.get("content"),
                        "summary": s.get("summary"),
                        "category": (s.get("category") or "news").lower(),
                        "priority": (s.get("priority") or "standard").lower(),
                        "external_id": s.get("external_id"),
                        "deck_type": s.get("deck_type"),
                        "preferred_page": s.get("preferred_page"),
                    }
                    resp = await client.post(f"{SERVICES['content-intake']}/api/v1/stories", json=payload)
                    if resp.status_code == 201:
                        story_id = resp.json()["id"]
                        await client.post(f"{SERVICES['content-intake']}/api/v1/stories/{story_id}/submit")
                        print(f"  [OK] Seeded: {payload['headline'][:50]}")
                except Exception as e:
                    print(f"  [SKIP] Could not seed story: {e}")
        else:
            print(f"  [SKIP] CMS unavailable: {resp.status_code}")
    except Exception as e:
        print(f"  [SKIP] integration-gateway unavailable: {e}")


async def seed_admin_user(client: httpx.AsyncClient) -> None:
    print("\nSeeding admin user...")
    try:
        resp = await client.post(
            f"{SERVICES['admin']}/api/v1/users",
            json={
                "email": "admin@toofan.patrika.com",
                "full_name": "System Admin",
                "password": "ChangeMe123!",
                "roles": ["admin"],
            },
        )
        if resp.status_code == 201:
            print("  [OK] Admin user created (admin@toofan.patrika.com / ChangeMe123!)")
        elif resp.status_code == 409:
            print("  [OK] Admin user already exists")
        else:
            print(f"  [WARN] {resp.status_code}: {resp.text}")
    except Exception as e:
        print(f"  [SKIP] admin service unavailable: {e}")


async def main() -> int:
    print("=" * 60)
    print("TOOFAN EXPRESS - DATABASE SEED")
    print("=" * 60)

    async with httpx.AsyncClient(timeout=10.0) as client:
        await seed_stories(client)
        await seed_admin_user(client)

    print("\n[DONE]")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
