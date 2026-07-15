"""
Aggregate operational data into one dashboard summary.

Pulls live incidents from an Incident Tracker API instance (my other project),
computes headline numbers (open counts by severity, oldest unresolved, mean
time since open), and degrades gracefully: if the upstream API is unreachable,
the console flips to demo mode with seeded data instead of crashing — a
dashboard that dies when its source dies is useless during an outage,
which is precisely when you need it.
"""
import time
from datetime import datetime, timezone
from typing import Any

import httpx

DEMO_INCIDENTS = [
    {"id": 1, "title": "Payments API returning 500s", "severity": "SEV1",
     "status": "INVESTIGATING", "service": "payments-api",
     "created_at": "2026-07-05T09:12:00+00:00"},
    {"id": 2, "title": "Slow queries on orders DB", "severity": "SEV3",
     "status": "OPEN", "service": "orders-db",
     "created_at": "2026-07-05T10:40:00+00:00"},
    {"id": 3, "title": "Login latency spike resolved", "severity": "SEV2",
     "status": "RESOLVED", "service": "auth-api",
     "created_at": "2026-07-04T22:05:00+00:00"},
]

SEV_ORDER = ["SEV1", "SEV2", "SEV3", "SEV4"]


def fetch_incidents(base_url: str, timeout: float = 3.0) -> tuple[list[dict], bool]:
    """Return (incidents, live). live=False means we fell back to demo data."""
    try:
        resp = httpx.get(f"{base_url.rstrip('/')}/incidents", timeout=timeout)
        resp.raise_for_status()
        return resp.json(), True
    except Exception:
        return DEMO_INCIDENTS, False


def _age_minutes(created_at: str, now: datetime | None = None) -> float:
    now = now or datetime.now(timezone.utc)
    try:
        created = datetime.fromisoformat(created_at)
        return max((now - created).total_seconds() / 60, 0)
    except (ValueError, TypeError):
        return 0.0


def summarize(incidents: list[dict]) -> dict[str, Any]:
    """Turn a raw incident list into the numbers a dashboard shows."""
    open_incidents = [i for i in incidents if i.get("status") != "RESOLVED"]

    by_severity = {sev: 0 for sev in SEV_ORDER}
    for inc in open_incidents:
        sev = inc.get("severity", "SEV4")
        by_severity[sev] = by_severity.get(sev, 0) + 1

    ages = [_age_minutes(i.get("created_at", "")) for i in open_incidents]
    oldest = max(ages) if ages else 0.0

    # Health verdict mirrors on-call intuition: any SEV1 => critical.
    if by_severity.get("SEV1"):
        health = "CRITICAL"
    elif by_severity.get("SEV2"):
        health = "DEGRADED"
    elif open_incidents:
        health = "WATCH"
    else:
        health = "HEALTHY"

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "health": health,
        "total": len(incidents),
        "open": len(open_incidents),
        "resolved": len(incidents) - len(open_incidents),
        "by_severity": by_severity,
        "oldest_open_minutes": round(oldest, 1),
        "incidents": sorted(
            incidents,
            key=lambda i: (i.get("status") == "RESOLVED",
                           SEV_ORDER.index(i.get("severity", "SEV4"))
                           if i.get("severity") in SEV_ORDER else 99),
        )[:12],
    }
