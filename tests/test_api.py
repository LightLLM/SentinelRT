"""API integration tests against FastAPI TestClient."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
# Isolate from the live server's SQLite file before importing the app
os.environ["SENTINEL_DB"] = str(ROOT / "backend" / "data" / "sentinel-pytest.db")
sys.path.insert(0, str(ROOT / "backend"))

from fastapi.testclient import TestClient

from app.main import app, engine


@pytest.fixture(autouse=True)
def reset_engine():
    engine.command("set_bridge", fault_mask=1)
    engine.command("set_ai", fault_mask=1)
    engine.command("clear_fault", fault_mask=0xFF)
    engine.command("reset", auth_token=0xA11CED00)
    engine.command("stop")
    yield


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


def test_health(client: TestClient):
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["ok"] is True
    assert body["execution_mode"] == "HOST_SIM"


def test_inject_and_telemetry(client: TestClient):
    r = client.post("/api/faults/inject/overtemp")
    assert r.status_code == 200
    assert r.json()["safe_stop_latched"] is True
    tel = client.get("/api/telemetry").json()
    assert tel["fault_flags"] & 1


def test_unauthorized_reset_api(client: TestClient):
    client.post("/api/faults/inject/vibration")
    client.post("/api/faults/clear")
    r = client.post(
        "/api/command",
        json={"cmd": "reset", "operator_id": "op-demo", "supervisor_approved": False},
    )
    assert r.status_code == 403


def test_authorized_reset_api(client: TestClient):
    client.post("/api/faults/inject/overtemp")
    client.post("/api/faults/clear")
    r = client.post(
        "/api/command",
        json={"cmd": "reset", "operator_id": "sup-alice", "supervisor_approved": True},
    )
    assert r.status_code == 200
    assert r.json()["accepted"] is True


def test_ai_outage(client: TestClient):
    r = client.post("/api/demo/ai-outage?available=false")
    assert r.status_code == 200
    rec = client.get("/api/recovery").json()
    assert rec["fallback_rule_based"] is True


def test_bridge_disconnect(client: TestClient):
    client.post("/api/demo/bridge-disconnect?connected=false")
    r = client.post("/api/faults/inject/overtemp")
    assert r.status_code == 503
    client.post("/api/demo/bridge-disconnect?connected=true")


def test_latency_endpoint(client: TestClient):
    client.post("/api/command", json={"cmd": "start", "operator_id": "op-demo"})
    r = client.get("/api/analytics/latency")
    assert r.status_code == 200
    assert r.json()["source"] == "HOST_SIM"


def test_architecture(client: TestClient):
    r = client.get("/api/architecture")
    assert r.status_code == 200
    body = r.json()
    assert isinstance(body["qnx_sdp_available"], bool)
    assert body["execution_mode"] in ("HOST_SIM", "NATIVE_QNX", "DISCONNECTED")
    assert any(layer["name"] == "QNX Native Engine" for layer in body["layers"])
    assert "never claims NATIVE_QNX" in " ".join(body["notes"])


def test_export_report(client: TestClient):
    r = client.get("/api/incidents/export/report")
    assert r.status_code == 200
    assert "SentinelRT Incident Report" in r.text
