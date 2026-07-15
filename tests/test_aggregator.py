"""Tests for the aggregation logic. Run: pytest -v"""
from app.aggregator import summarize, fetch_incidents, DEMO_INCIDENTS


def _inc(sev="SEV3", status="OPEN", created="2026-07-05T09:00:00+00:00"):
    return {"id": 1, "title": "t", "severity": sev, "status": status,
            "service": "svc", "created_at": created}


def test_health_critical_on_sev1():
    s = summarize([_inc("SEV1")])
    assert s["health"] == "CRITICAL"


def test_health_degraded_on_sev2():
    s = summarize([_inc("SEV2")])
    assert s["health"] == "DEGRADED"


def test_health_healthy_when_all_resolved():
    s = summarize([_inc("SEV1", status="RESOLVED")])
    assert s["health"] == "HEALTHY"
    assert s["open"] == 0
    assert s["resolved"] == 1


def test_by_severity_counts_only_open():
    s = summarize([_inc("SEV1"), _inc("SEV1"), _inc("SEV1", status="RESOLVED")])
    assert s["by_severity"]["SEV1"] == 2


def test_sorting_puts_open_sev1_first():
    s = summarize([_inc("SEV3"), _inc("SEV1"), _inc("SEV2", status="RESOLVED")])
    assert s["incidents"][0]["severity"] == "SEV1"
    assert s["incidents"][-1]["status"] == "RESOLVED"


def test_fetch_falls_back_to_demo_when_unreachable():
    incidents, live = fetch_incidents("http://localhost:1", timeout=0.3)
    assert live is False
    assert incidents == DEMO_INCIDENTS
