"""Prometheus metrics for the Layout Engine.

Tracks solver runtime, status distribution, and component counts per
page. Exposed at /metrics for scraping by Prometheus.
"""
from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from fastapi import FastAPI, Request, Response
from prometheus_client import (
    CollectorRegistry,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

REGISTRY = CollectorRegistry()

SOLVER_REQUESTS = Counter(
    "toofan_layout_solver_requests_total",
    "Total solver invocations",
    labelnames=("status",),
    registry=REGISTRY,
)

SOLVER_RUNTIME = Histogram(
    "toofan_layout_solver_runtime_ms",
    "Solver runtime in milliseconds",
    labelnames=("algorithm",),
    buckets=(10, 50, 100, 250, 500, 1000, 2500, 5000, 10000),
    registry=REGISTRY,
)

COMPONENTS_PER_PAGE = Histogram(
    "toofan_layout_components_per_page",
    "Number of components placed per page",
    buckets=(1, 5, 10, 20, 30, 50, 100),
    registry=REGISTRY,
)

ACTIVE_SOLVES = Gauge(
    "toofan_layout_active_solves",
    "Currently running solver invocations",
    registry=REGISTRY,
)


def register_metrics(app: FastAPI) -> None:
    @app.get("/metrics")
    async def metrics() -> Response:
        return Response(generate_latest(REGISTRY), media_type="text/plain")


def track_solver(algorithm: str = "ortools") -> Callable:
    """Decorator that records solver runtime + status."""
    def decorator(fn: Callable) -> Callable:
        async def wrapper(*args: Any, **kwargs: Any):
            ACTIVE_SOLVES.inc()
            start = time.perf_counter()
            status = "ok"
            try:
                result = await fn(*args, **kwargs) if _is_coro(fn) else fn(*args, **kwargs)
                status = getattr(result, "solver_status", "ok")
                return result
            except Exception:
                status = "error"
                raise
            finally:
                elapsed_ms = (time.perf_counter() - start) * 1000
                SOLVER_RUNTIME.labels(algorithm=algorithm).observe(elapsed_ms)
                SOLVER_REQUESTS.labels(status=status).inc()
                ACTIVE_SOLVES.dec()
        return wrapper
    return decorator


def _is_coro(fn: Callable) -> bool:
    import inspect
    return inspect.iscoroutinefunction(fn)
