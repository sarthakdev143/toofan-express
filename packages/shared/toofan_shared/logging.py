"""Structured logging setup (structlog).

All services call `setup_logging()` once at startup. Logs are JSON-formatted
in production and pretty-printed in development.
"""
from __future__ import annotations

import logging
import sys

import structlog

from toofan_shared.config import get_settings


def setup_logging(service_name: str | None = None) -> None:
    settings = get_settings()
    name = service_name or settings.service_name

    timestamper = structlog.processors.TimeStamper(fmt="iso", utc=True)

    shared_processors: list = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        timestamper,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]

    if settings.is_production:
        renderer = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=shared_processors + [renderer],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelName(settings.log_level)
        ),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
        cache_logger_on_first_use=True,
    )

    # Bridge stdlib logging
    logging.basicConfig(
        level=settings.log_level,
        format="%(message)s",
        stream=sys.stderr,
    )

    structlog.contextvars.bind_contextvars(service=name, env=settings.environment)


def get_logger(name: str | None = None):
    return structlog.get_logger(name)
