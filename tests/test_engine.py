"""Host-sim engine tests — labeled HOST_SIM, not native QNX."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.engine_sim import QnxEngineSim
from app.protocol import (
    FAULT_HEARTBEAT_LOSS,
    FAULT_NONE,
    FAULT_OVERTEMP,
    FAULT_VIBRATION,
    SUPERVISOR_TOKEN,
    MachineState,
)
from app.analytics import compute_latency_stats
from app.recovery import ai_recommendation
from app.operators import check_operator, resolve_auth_token


def test_normal_operation():
    eng = QnxEngineSim()
    r = eng.command("start")
    assert r.accepted
    eng._tick(0.05)
    snap = eng.snapshot()
    assert snap.state == MachineState.RUNNING
    assert snap.fault_flags == FAULT_NONE
    assert snap.execution_mode == "HOST_SIM"


def test_overtemperature():
    eng = QnxEngineSim()
    eng.command("start")
    eng.command("inject_fault", fault_mask=FAULT_OVERTEMP)
    snap = eng.snapshot()
    assert snap.fault_flags & FAULT_OVERTEMP
    assert snap.safe_stop_latched
    assert snap.state == MachineState.SAFE_STOP


def test_excessive_vibration():
    eng = QnxEngineSim()
    eng.command("inject_fault", fault_mask=FAULT_VIBRATION)
    assert eng.snapshot().fault_flags & FAULT_VIBRATION
    assert eng.snapshot().safe_stop_latched


def test_heartbeat_failure():
    eng = QnxEngineSim()
    eng.command("inject_fault", fault_mask=FAULT_HEARTBEAT_LOSS)
    assert eng.snapshot().fault_flags & FAULT_HEARTBEAT_LOSS


def test_concurrent_faults():
    eng = QnxEngineSim()
    mask = FAULT_OVERTEMP | FAULT_VIBRATION | FAULT_HEARTBEAT_LOSS
    eng.command("inject_fault", fault_mask=mask)
    snap = eng.snapshot()
    assert snap.fault_flags == mask
    assert snap.safe_stop_latched


def test_unauthorized_reset():
    eng = QnxEngineSim()
    eng.command("inject_fault", fault_mask=FAULT_OVERTEMP)
    eng.command("clear_fault", fault_mask=FAULT_OVERTEMP)
    denied = eng.command("reset", auth_token=0)
    assert not denied.accepted
    assert eng.snapshot().safe_stop_latched


def test_recovery_after_clearance():
    eng = QnxEngineSim()
    eng.command("inject_fault", fault_mask=FAULT_OVERTEMP)
    eng.command("clear_fault", fault_mask=FAULT_OVERTEMP)
    ok = eng.command("reset", auth_token=SUPERVISOR_TOKEN)
    assert ok.accepted
    snap = eng.snapshot()
    assert not snap.safe_stop_latched
    assert snap.fault_flags == FAULT_NONE


def test_ai_outage_fallback():
    rec = ai_recommendation(FAULT_OVERTEMP, ai_available=False)
    assert rec.fallback_rule_based
    assert not rec.ai_generated
    assert "never override" in rec.caution.lower() or "authoritative" in rec.caution.lower()


def test_operator_qualification():
    assert check_operator("op-demo").qualified
    assert not check_operator("op-demo").can_reset
    assert check_operator("sup-alice").can_reset
    assert resolve_auth_token("op-demo", True) == 0
    assert resolve_auth_token("sup-alice", True) == SUPERVISOR_TOKEN


def test_latency_stats_not_fabricated():
    stats = compute_latency_stats([], source="HOST_SIM")
    assert stats.count == 0
    eng = QnxEngineSim()
    for _ in range(10):
        eng.command("start")
    stats = compute_latency_stats(list(eng.latency_samples), source="HOST_SIM")
    assert stats.count == 10
    assert stats.max_ns >= stats.median_ns
    assert stats.source == "HOST_SIM"


def test_invalid_command():
    eng = QnxEngineSim()
    r = eng.command("not_a_real_cmd")
    assert not r.accepted
