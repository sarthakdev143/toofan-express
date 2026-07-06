"""Integration Gateway Service (M9).

Abstracts all external systems (Patrika CMS, LayOutX ad software, ERP)
behind a single internal API. The rest of Toofan Express only talks
to this gateway - never to external systems directly.

Strategy: Mock-First
  - All clients have a Mock + Real implementation
  - USE_MOCK=True (default) -> Mock returns realistic dummy data
  - USE_MOCK=False -> Real client calls actual external APIs
  - Switching is a 1-day transformer update (see docs/api-contract.md)
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.events import get_event_bus
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import cms, layoutx, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("integration-gateway")
    log = get_logger(__name__)
    use_mock = os.environ.get("USE_MOCK", "true").lower() == "true"
    log.info("service.starting", service="integration-gateway", use_mock=use_mock)
    yield
    log.info("service.stopping", service="integration-gateway")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express - Integration Gateway (M9)",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)
    app.include_router(health.router, prefix="/health", tags=["health"])
    app.include_router(cms.router, prefix="/api/v1/cms", tags=["cms"])
    app.include_router(layoutx.router, prefix="/api/v1/layoutx", tags=["layoutx"])
    return app


app = create_app()
