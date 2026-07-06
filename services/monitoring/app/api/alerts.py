"""Alerts API - list, acknowledge, and configure alert rules."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from toofan_shared.db import get_session
from toofan_shared.logging import get_logger

router = APIRouter()
log = get_logger(__name__)


class AlertRule(BaseModel):
    name: str
    metric: str
    threshold: float
    operator: str = ">"  # >, <, ==, !=, >=, <=
    severity: str = "warning"  # info, warning, critical
    cooldown_minutes: int = 15
    channels: list[str] = Field(default_factory=lambda: ["slack"])


@router.get("/rules")
async def list_rules(session: AsyncSession = Depends(get_session)) -> list[dict]:
    """List configured alert rules (in production: stored in DB)."""
    return [
        {
            "name": "solver_timeout_rate",
            "metric": "rate(toofan_layout_solver_requests_total{status=\"timeout\"}[5m])",
            "threshold": 0.1,
            "operator": ">",
            "severity": "critical",
            "channels": ["slack", "pagerduty"],
        },
        {
            "name": "preflight_failure_rate",
            "metric": "rate(toofan_preflight_failures_total[5m])",
            "threshold": 0.05,
            "operator": ">",
            "severity": "warning",
            "channels": ["slack"],
        },
        {
            "name": "hotfolder_delivery_failure",
            "metric": "rate(toofan_hotfolder_deliveries_total{status=\"failed\"}[5m])",
            "threshold": 0.0,
            "operator": ">",
            "severity": "critical",
            "channels": ["slack", "pagerduty", "sms"],
        },
        {
            "name": "stuck_pages_count",
            "metric": "toofan_stuck_pages_count",
            "threshold": 5,
            "operator": ">",
            "severity": "warning",
            "channels": ["slack"],
        },
    ]


@router.post("/rules")
async def create_rule(rule: AlertRule) -> dict:
    """Create a new alert rule (stub - would persist to DB)."""
    log.info("alert.rule.created", name=rule.name, metric=rule.metric)
    return {"status": "created", "rule_id": str(uuid.uuid4()), "rule": rule.model_dump()}


@router.get("/active")
async def active_alerts() -> list[dict]:
    """List currently firing alerts."""
    return [
        {
            "alert_id": "alert-001",
            "rule": "preflight_failure_rate",
            "severity": "warning",
            "message": "Preflight failure rate is 7.2% (threshold 5%)",
            "fired_at": datetime.now(timezone.utc).isoformat(),
            "acknowledged": False,
        },
    ]


@router.post("/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, acker: str) -> dict:
    log.info("alert.acknowledged", alert_id=alert_id, acker=acker)
    return {"status": "acknowledged", "alert_id": alert_id, "acked_by": acker}
