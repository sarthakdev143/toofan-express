"""Central metrics store for the Monitoring Service."""
from __future__ import annotations

from prometheus_client import Counter, Gauge, Histogram, CollectorRegistry

REGISTRY = CollectorRegistry()

# Edition-level metrics
EDITIONS_IN_PROGRESS = Gauge(
    "toofan_editions_in_progress",
    "Editions currently being produced",
    labelnames=("city",),
    registry=REGISTRY,
)

# Pipeline stage counters
PIPELINE_EVENTS = Counter(
    "toofan_pipeline_events_total",
    "Total pipeline events received by topic",
    labelnames=("topic",),
    registry=REGISTRY,
)

# Solver runtime (mirrored from layout-engine for centralised dashboards)
SOLVER_RUNTIME_MS = Histogram(
    "toofan_solver_runtime_ms_observed",
    "Solver runtime observed by monitoring service",
    labelnames=("status",),
    buckets=(10, 50, 100, 250, 500, 1000, 2500, 5000),
    registry=REGISTRY,
)

# Preflight failures
PREFLIGHT_FAILURES = Counter(
    "toofan_preflight_failures_total",
    "Total preflight validation failures",
    labelnames=("check",),
    registry=REGISTRY,
)

# Hotfolder delivery
HOTFOLDER_DELIVERIES = Counter(
    "toofan_hotfolder_deliveries_total",
    "Total PDFs delivered to hotfolder",
    labelnames=("edition", "status"),
    registry=REGISTRY,
)

# Active alerts
ACTIVE_ALERTS = Gauge(
    "toofan_active_alerts",
    "Currently active alerts",
    labelnames=("severity",),
    registry=REGISTRY,
)
