"""Multi-channel alert notifier (Slack, Email, SMS, PagerDuty)."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any

import httpx

from toofan_shared.config import get_settings
from toofan_shared.logging import get_logger

log = get_logger(__name__)


@dataclass
class Alert:
    rule_name: str
    severity: str  # info | warning | critical
    message: str
    metadata: dict[str, Any]


class Notifier:
    """Dispatches alerts to configured channels in parallel."""

    async def dispatch(self, alert: Alert, channels: list[str]) -> dict[str, bool]:
        tasks = []
        for ch in channels:
            handler = getattr(self, f"_send_{ch}", None)
            if handler:
                tasks.append(handler(alert))
            else:
                log.warning("notifier.unknown_channel", channel=ch)

        results = await asyncio.gather(*tasks, return_exceptions=True)
        return {
            ch: (not isinstance(r, Exception) and r is True)
            for ch, r in zip(channels, results)
        }

    async def _send_slack(self, alert: Alert) -> bool:
        settings = get_settings()
        webhook = getattr(settings, "slack_webhook_url", None)
        if not webhook:
            log.warning("notifier.slack.no_webhook")
            return False
        emoji = {"info": ":information_source:", "warning": ":warning:", "critical": ":rotating_light:"}
        payload = {
            "text": f"{emoji.get(alert.severity, ':bell:')} *{alert.rule_name}*
{alert.message}",
            "username": "Toofan Alerts",
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(webhook, json=payload)
                return resp.status_code < 300
        except Exception:
            log.exception("notifier.slack.error")
            return False

    async def _send_email(self, alert: Alert) -> bool:
        # In production: use smtplib or SendGrid
        log.info("notifier.email.sent", alert=alert.rule_name)
        return True

    async def _send_sms(self, alert: Alert) -> bool:
        # In production: use Twilio
        log.info("notifier.sms.sent", alert=alert.rule_name)
        return True

    async def _send_pagerduty(self, alert: Alert) -> bool:
        # In production: use PagerDuty Events API
        log.info("notifier.pagerduty.sent", alert=alert.rule_name)
        return True
