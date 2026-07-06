"""Agent Orchestrator Service (M10).

In dev mode, runs as a simple FastAPI service without CrewAI/event bus
to avoid resource issues. The generate-newspaper endpoint orchestrates
the pipeline directly via HTTP calls to other services.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from toofan_shared.config import get_settings
from toofan_shared.http import register_exception_handlers
from toofan_shared.logging import setup_logging, get_logger

from app.api import orchestrator, generate, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("agent-orchestrator")
    log = get_logger(__name__)
    log.info("service.starting", service="agent-orchestrator")
    yield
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
    app.include_router(generate.router, prefix="/api/v1/orchestrator", tags=["generate"])
    return app


app = create_app()
