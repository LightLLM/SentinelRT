"""
Live end-to-end checks against a running API (default http://127.0.0.1:8080).

Skip automatically when the server is not reachable:
  pytest tests/test_e2e_live.py -v
"""
from __future__ import annotations

import os

import httpx
import pytest

BASE = os.environ.get("SENTINEL_API", "http://127.0.0.1:8080")


def _available() -> bool:
    try:
        r = httpx.get(f"{BASE}/api/health", timeout=2.0)
        return r.status_code == 200 and r.json().get("ok") is True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(not _available(), reason="live API not running")


@pytest.fixture()
def client():
    with httpx.Client(base_url=BASE, timeout=10.0) as c:
        # Restore known-good baseline before each live scenario
        c.post("/api/demo/bridge-disconnect", params={"connected": True})
        c.post("/api/demo/ai-outage", params={"available": True})
        c.post("/api/faults/clear", params={"fault_mask": 0xFF})
        c.post(
            "/api/command",
            json={
                "cmd": "reset",
                "operator_id": "sup-alice",
                "supervisor_approved": True,
            },
        )
        c.post("/api/command", json={"cmd": "start", "operator_id": "op-demo"})
        yield c


def test_live_health_and_mode(client: httpx.Client):
    h = client.get("/api/health").json()
    assert h["ok"] is True
    assert h["execution_mode"] == "HOST_SIM"
    assert h["bridge_connected"] is True


def test_live_normal_running(client: httpx.Client):
    tel = client.get("/api/telemetry").json()
    assert tel["state"] == 2  # RUNNING
    assert tel["fault_flags"] == 0
    assert tel["safe_stop_latched"] is False


def test_live_overtemp_safe_stop(client: httpx.Client):
    r = client.post("/api/faults/inject/overtemp")
    assert r.status_code == 200
    body = r.json()
    assert body["safe_stop_latched"] is True
    assert body["fault_flags"] & 1
    tel = client.get("/api/telemetry").json()
    assert tel["state"] == 4  # SAFE_STOP
    assert tel["temperature_c"] >= 75


def test_live_vibration(client: httpx.Client):
    r = client.post("/api/faults/inject/vibration")
    assert r.status_code == 200
    assert r.json()["fault_flags"] & 2


def test_live_heartbeat(client: httpx.Client):
    r = client.post("/api/faults/inject/heartbeat")
    assert r.status_code == 200
    assert r.json()["fault_flags"] & 4


def test_live_concurrent(client: httpx.Client):
    r = client.post("/api/faults/inject/concurrent")
    assert r.status_code == 200
    assert r.json()["fault_flags"] == 7


def test_live_unauthorized_then_authorized_reset(client: httpx.Client):
    client.post("/api/faults/inject/overtemp")
    client.post("/api/faults/clear")
    denied = client.post(
        "/api/command",
        json={"cmd": "reset", "operator_id": "op-demo", "supervisor_approved": False},
    )
    assert denied.status_code == 403
    ok = client.post(
        "/api/command",
        json={
            "cmd": "reset",
            "operator_id": "sup-alice",
            "supervisor_approved": True,
        },
    )
    assert ok.status_code == 200
    assert ok.json()["accepted"] is True
    tel = client.get("/api/telemetry").json()
    assert tel["safe_stop_latched"] is False


def test_live_ai_outage_fallback(client: httpx.Client):
    client.post("/api/demo/ai-outage", params={"available": False})
    rec = client.get("/api/recovery").json()
    assert rec["fallback_rule_based"] is True
    assert "override" in rec["caution"].lower() or "authoritative" in rec["caution"].lower()
    client.post("/api/demo/ai-outage", params={"available": True})


def test_live_bridge_disconnect(client: httpx.Client):
    client.post("/api/demo/bridge-disconnect", params={"connected": False})
    r = client.post("/api/faults/inject/overtemp")
    assert r.status_code == 503
    client.post("/api/demo/bridge-disconnect", params={"connected": True})


def test_live_latency_and_incidents(client: httpx.Client):
    client.post("/api/command", json={"cmd": "stop", "operator_id": "op-demo"})
    lat = client.get("/api/analytics/latency").json()
    assert lat["source"] == "HOST_SIM"
    assert lat["count"] >= 1
    assert lat["max_ns"] >= lat["median_ns"]
    incidents = client.get("/api/incidents").json()
    assert isinstance(incidents, list)
    assert len(incidents) >= 1


def test_live_export_and_architecture(client: httpx.Client):
    report = client.get("/api/incidents/export/report")
    assert report.status_code == 200
    assert "SentinelRT Incident Report" in report.text
    arch = client.get("/api/architecture").json()
    assert isinstance(arch["qnx_sdp_available"], bool)
    assert any(l["name"] == "QNX Native Engine" for l in arch["layers"])
