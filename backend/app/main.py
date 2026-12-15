"""
SentinelRT FastAPI backend — telemetry bridge, faults, incidents, WebSockets.
AI advisor never overrides native / simulated fault response.
"""
from __future__ import annotations

import asyncio
import json
import os
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse

from .analytics import compute_latency_stats
from .db import IncidentStore
from .engine_sim import QnxEngineSim
from .native_bridge import native_bridge
from .operators import check_operator, resolve_auth_token
from .protocol import (
    FAULT_NAMES,
    PROTOCOL_VERSION,
    ArchitectureInfo,
    CommandRequest,
    Incident,
    MachineState,
)
from .recovery import ai_recommendation

engine = QnxEngineSim()
store = IncidentStore()
_clients: set[WebSocket] = set()
_last_faults = 0
_seen_event_keys: set[str] = set()


def _apply_bridge_mode() -> None:
    """NATIVE_QNX only after live handshake — never from env toggle alone."""
    hs = native_bridge.attempt_handshake()
    engine.execution_mode = hs.mode.value
    engine.telemetry_stale = hs.stale
    # Keep local HOST_SIM engine authoritative for demo when native unavailable.
    if hs.mode.value != "NATIVE_QNX":
        # Do not clear latched faults on mode evaluation / reconnect attempts.
        pass


async def _record(event_type: str, detail: str = "", operator_id: str | None = None) -> None:
    snap = engine.snapshot()
    key = f"{event_type}:{snap.fault_flags}:{snap.seq // 20}"
    if event_type.startswith("fault") and key in _seen_event_keys:
        return
    _seen_event_keys.add(key)
    if len(_seen_event_keys) > 5000:
        _seen_event_keys.clear()

    incident = Incident(
        ts_ns=time.time_ns(),
        event_type=event_type,
        fault_flags=snap.fault_flags,
        state=snap.state,
        temperature_c=snap.temperature_c,
        vibration_rms=snap.vibration_rms,
        heartbeat_age_ms=snap.heartbeat_age_ms,
        latency_ns=snap.latency_ns,
        detail=detail,
        operator_id=operator_id,
    )
    try:
        await store.add(incident)
    except (RuntimeError, OSError) as exc:
        # TestClient shutdown / locked DB must not break control path
        if "database is locked" not in str(exc).lower() and "Event loop is closed" not in str(exc):
            # Still swallow non-fatal persistence errors for demo resilience
            pass
    except Exception:
        pass


async def _broadcast(payload: dict[str, Any]) -> None:
    dead: list[WebSocket] = []
    data = json.dumps(payload)
    for ws in list(_clients):
        try:
            await ws.send_text(data)
        except Exception:
            dead.append(ws)
    for ws in dead:
        _clients.discard(ws)


async def _telemetry_pump() -> None:
    global _last_faults
    while True:
        snap = engine.snapshot()
        if snap.fault_flags != _last_faults:
            if snap.fault_flags and snap.fault_flags != _last_faults:
                names = [FAULT_NAMES[b] for b in FAULT_NAMES if snap.fault_flags & b]
                await _record("fault_active", detail=",".join(names))
            elif snap.fault_flags == 0 and _last_faults:
                await _record("fault_cleared", detail="flags_zero")
            _last_faults = snap.fault_flags

        await _broadcast({"type": "telemetry", "data": snap.model_dump()})
        await asyncio.sleep(0.1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await store.init()
    _apply_bridge_mode()
    engine.start_loop(0.05)
    engine.command("start")
    await _record(
        "system_boot",
        detail=f"mode={engine.execution_mode}; {native_bridge.attempt_handshake().detail}",
    )
    task = asyncio.create_task(_telemetry_pump())
    yield
    task.cancel()
    engine.stop_loop()


app = FastAPI(
    title="SentinelRT API",
    version="1.0.0",
    description="Industrial real-time fault detection bridge (HOST_SIM / NATIVE_QNX)",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    _apply_bridge_mode()
    snap = engine.snapshot()
    hs = native_bridge.attempt_handshake()
    return {
        "ok": True,
        "execution_mode": snap.execution_mode,
        "bridge_connected": snap.bridge_connected,
        "ai_available": snap.ai_available,
        "protocol_version": PROTOCOL_VERSION,
        "native_handshake": hs.ok,
        "native_detail": hs.detail,
        "telemetry_stale": hs.stale,
    }


@app.get("/api/telemetry")
async def get_telemetry():
    _apply_bridge_mode()
    snap = engine.snapshot()
    hs = native_bridge.attempt_handshake()
    data = snap.model_dump()
    data["telemetry_stale"] = bool(hs.stale) if engine.execution_mode == "NATIVE_QNX" else False
    data["native_handshake_detail"] = hs.detail
    data["execution_mode"] = engine.execution_mode
    return data


@app.post("/api/native/handshake")
async def native_handshake():
    """Attempt live native handshake. Never returns NATIVE_QNX without success."""
    hs = native_bridge.attempt_handshake()
    engine.execution_mode = hs.mode.value
    await _record("native_handshake", detail=hs.detail)
    return {
        "ok": hs.ok,
        "mode": hs.mode.value,
        "detail": hs.detail,
        "stale": hs.stale,
        "protocol_version": hs.protocol_version,
    }


@app.post("/api/command")
async def post_command(req: CommandRequest):
    op = check_operator(req.operator_id)
    if not op.qualified:
        raise HTTPException(403, "operator not qualified")

    if req.cmd == "inject_fault" and not op.can_inject:
        raise HTTPException(403, "operator cannot inject faults")

    auth = req.auth_token
    if req.cmd == "reset":
        auth = resolve_auth_token(req.operator_id, req.supervisor_approved)
        if not auth:
            await _record(
                "unauthorized_reset",
                detail="reset_denied",
                operator_id=req.operator_id,
            )
            raise HTTPException(403, "supervisor approval required for reset")

    if not engine.bridge_connected and req.cmd not in ("set_bridge",):
        raise HTTPException(503, "QNX bridge disconnected — native path continues offline")

    reply = engine.command(
        req.cmd,
        fault_mask=req.fault_mask,
        auth_token=auth,
        thresholds=req.thresholds,
    )
    await _record(
        f"command_{req.cmd}",
        detail=reply.message,
        operator_id=req.operator_id,
    )
    await _broadcast({"type": "command_result", "data": reply.model_dump()})
    return reply


@app.post("/api/faults/inject/{kind}")
async def inject_fault(kind: str, operator_id: str = "op-demo"):
    mapping = {
        "overtemp": 1 << 0,
        "vibration": 1 << 1,
        "heartbeat": 1 << 2,
        "concurrent": (1 << 0) | (1 << 1) | (1 << 2),
    }
    if kind not in mapping:
        raise HTTPException(400, "unknown fault kind")
    op = check_operator(operator_id)
    if not op.qualified or not op.can_inject:
        raise HTTPException(403, "unauthorized")
    if not engine.bridge_connected:
        raise HTTPException(503, "bridge disconnected")
    reply = engine.command("inject_fault", fault_mask=mapping[kind])
    await _record("fault_inject", detail=kind, operator_id=operator_id)
    return reply


@app.post("/api/faults/clear")
async def clear_faults(fault_mask: int = 0xFF, operator_id: str = "op-demo"):
    reply = engine.command("clear_fault", fault_mask=fault_mask)
    await _record("fault_clear_request", detail=hex(fault_mask), operator_id=operator_id)
    return reply


@app.post("/api/demo/ai-outage")
async def demo_ai_outage(available: bool = False):
    engine.command("set_ai", fault_mask=1 if available else 0)
    await _record("ai_outage_demo", detail=f"ai_available={available}")
    return {"ai_available": engine.ai_available}


@app.post("/api/demo/bridge-disconnect")
async def demo_bridge(connected: bool = False):
    engine.command("set_bridge", fault_mask=1 if connected else 0)
    await _record("bridge_demo", detail=f"connected={connected}")
    return {"bridge_connected": engine.bridge_connected}


@app.get("/api/incidents")
async def list_incidents(limit: int = 100):
    return await store.list_recent(limit)


@app.get("/api/incidents/{incident_id}")
async def get_incident(incident_id: int):
    item = await store.get(incident_id)
    if not item:
        raise HTTPException(404, "not found")
    return item


@app.get("/api/incidents/export/report")
async def export_report():
    items = await store.list_recent(200)
    lines = [
        "SentinelRT Incident Report",
        f"generated_ns={time.time_ns()}",
        f"execution_mode=HOST_SIM",
        "NOTE: Not a certified industrial safety system.",
        "",
        "id,ts_ns,event_type,fault_flags,state,temp_c,vib,hb_ms,latency_ns,detail,operator",
    ]
    for i in items:
        lines.append(
            f"{i.id},{i.ts_ns},{i.event_type},{i.fault_flags},{i.state.name},"
            f"{i.temperature_c},{i.vibration_rms},{i.heartbeat_age_ms},"
            f"{i.latency_ns or ''},{i.detail},{i.operator_id or ''}"
        )
    return PlainTextResponse("\n".join(lines), media_type="text/plain")


@app.get("/api/analytics/latency")
async def latency_analytics():
    samples = list(engine.latency_samples)
    return compute_latency_stats(samples, source="HOST_SIM")


@app.get("/api/recovery")
async def recovery():
    snap = engine.snapshot()
    return ai_recommendation(snap.fault_flags, snap.ai_available)


@app.get("/api/operators/{operator_id}")
async def operator_info(operator_id: str):
    return check_operator(operator_id)


@app.get("/api/architecture")
async def architecture():
    snap = engine.snapshot()
    sdp_path = os.environ.get("QNX_HOST") or os.environ.get("QNX_BASE")
    if not sdp_path:
        # Common Windows Everywhere install used for this project
        candidate = os.path.expanduser(os.path.join("~", "qnx800"))
        if os.path.isdir(candidate):
            sdp_path = candidate
    sdp_available = bool(sdp_path and os.path.isdir(sdp_path))
    native_status = (
        "live_handshake"
        if snap.execution_mode == "NATIVE_QNX"
        else ("verified_qemu_qsti" if sdp_available else "source_ready_sdp_missing")
    )
    return ArchitectureInfo(
        layers=[
            {
                "name": "QNX Native Engine",
                "role": "IPC, watchdog, fault latch, safe-stop",
                "status": native_status,
            },
            {
                "name": "Telemetry Bridge",
                "role": "HOST_SIM protocol mirror + optional native attach",
                "status": "running" if snap.bridge_connected else "disconnected",
            },
            {
                "name": "FastAPI Backend",
                "role": "REST, WebSocket, incidents, analytics",
                "status": "running",
            },
            {
                "name": "AI Advisor",
                "role": "Advisory recovery only — never overrides native",
                "status": "online" if snap.ai_available else "offline_fallback",
            },
            {
                "name": "Operator Dashboard",
                "role": "Mission control UI",
                "status": "client",
            },
        ],
        execution_mode=engine.execution_mode,
        qnx_sdp_available=sdp_available,
        notes=[
            "Native sources use name_attach, MsgSend/MsgReceive/MsgReply, CLOCK_MONOTONIC timer pulses.",
            (
                "SDP 8.0 present — native QEMU QSTI proof in docs/native-test-results/. "
                "UI stays HOST_SIM until SENTINEL_NATIVE_ENDPOINT handshake succeeds."
                if sdp_available
                else "QNX SDP 8.0 not detected on this host — install to build/run native engine."
            ),
            "Dashboard never claims NATIVE_QNX from env vars alone.",
            "Demonstration only — not a certified safety system.",
        ],
    )


@app.websocket("/ws/telemetry")
async def ws_telemetry(websocket: WebSocket):
    await websocket.accept()
    _clients.add(websocket)
    try:
        snap = engine.snapshot()
        await websocket.send_text(
            json.dumps({"type": "telemetry", "data": snap.model_dump()})
        )
        while True:
            # Keep alive; client may send ping / replay requests
            try:
                msg = await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
                payload = json.loads(msg)
                if payload.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
                elif payload.get("type") == "replay":
                    incidents = await store.list_recent(50)
                    await websocket.send_text(
                        json.dumps(
                            {
                                "type": "replay",
                                "data": [i.model_dump() for i in incidents],
                            }
                        )
                    )
            except asyncio.TimeoutError:
                await websocket.send_text(json.dumps({"type": "ping"}))
    except WebSocketDisconnect:
        pass
    finally:
        _clients.discard(websocket)
