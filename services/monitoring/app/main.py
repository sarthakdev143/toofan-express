"""Monitoring & Alerting Service (M7).

Provides real-time dashboards, alerting, and analytics for the entire
Toofan Express platform. Subscribes to all events and aggregates them
into time-series metrics.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.events import get_event_bus
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import dashboard, alerts, health, metrics
from app.handlers import register_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("monitoring")
    log = get_logger(__name__)
    bus = get_event_bus()
    await bus.start()
    register_handlers()
    log.info("service.starting", service="monitoring")
    yield
    await bus.stop()
    log.info("service.stopping", service="monitoring")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express - Monitoring (M7)",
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
    app.include_router(metrics.router, tags=["metrics"])
    app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["dashboard"])
    app.include_router(alerts.router, prefix="/api/v1/alerts", tags=["alerts"])
    return app


app = create_app()
