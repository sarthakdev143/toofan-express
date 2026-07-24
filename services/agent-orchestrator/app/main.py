"""Agent Orchestrator Service (M10).

Coordinates the swarm of AI agents that automate the production pipeline:
  - Ingester Agent
  - Scorer Agent
  - Layout Solver Agent
  - Preview Renderer Agent
  - Validator Agent
  - Monitor Agent
  - Sync Agent
  - Fallback Agent

In production this uses CrewAI for multi-agent coordination. For dev,
we provide a thin in-process task queue that runs agents sequentially.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.events import get_event_bus
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import orchestrator, health
from app.handlers import register_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("agent-orchestrator")
    log = get_logger(__name__)
    bus = get_event_bus()
    await bus.start()
    register_handlers()
    log.info("service.starting", service="agent-orchestrator")
    yield
    await bus.stop()
    log.info("service.stopping", service="agent-orchestrator")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Toofan Express - Agent Orchestrator (M10)",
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
    app.include_router(orchestrator.router, prefix="/api/v1/orchestrator", tags=["orchestrator"])
    return app


app = create_app()
