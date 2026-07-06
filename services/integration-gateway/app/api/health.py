"""Health endpoints."""
from __future__ import annotations

import os
from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def health():
    return {
        "status": "ok",
        "service": "integration-gateway",
        "use_mock": os.environ.get("USE_MOCK", "true").lower() == "true",
    }
