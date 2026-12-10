"""Shared protocol constants matching qnx/include/sentinel_rt.h."""
from __future__ import annotations

from enum import IntEnum
from typing import Optional

from pydantic import BaseModel, Field

PROTOCOL_VERSION = 1
SUPERVISOR_TOKEN = 0xA11CED00

FAULT_NONE = 0
FAULT_OVERTEMP = 1 << 0
FAULT_VIBRATION = 1 << 1
FAULT_HEARTBEAT_LOSS = 1 << 2

FAULT_NAMES = {
    FAULT_OVERTEMP: "overtemperature",
    FAULT_VIBRATION: "excessive_vibration",
    FAULT_HEARTBEAT_LOSS: "heartbeat_loss",
}


class MachineState(IntEnum):
    BOOT = 0
    IDLE = 1
    RUNNING = 2
    FAULT = 3
    SAFE_STOP = 4
    RECOVERING = 5


class ExecutionMode(str):
    NATIVE_QNX = "NATIVE_QNX"
    HOST_SIM = "HOST_SIM"


class Thresholds(BaseModel):
    temp_limit_c: float = 75.0
    vibration_limit: float = 4.0
    heartbeat_timeout_ms: int = 500


class Telemetry(BaseModel):
    seq: int = 0
    mono_ns: int = 0
    temperature_c: float = 42.0
    vibration_rms: float = 0.8
    heartbeat_age_ms: int = 0
    fault_flags: int = 0
    state: MachineState = MachineState.IDLE
    safe_stop_latched: bool = False
    cell_name: str = "CELL-A1"
    execution_mode: str = ExecutionMode.HOST_SIM
    latency_ns: Optional[int] = None
    bridge_connected: bool = True
    ai_available: bool = True
    telemetry_stale: bool = False
    native_handshake_detail: str = ""


class CommandRequest(BaseModel):
    cmd: str
    fault_mask: int = 0
    auth_token: int = 0
    thresholds: Optional[Thresholds] = None
    operator_id: str = "op-demo"
    supervisor_approved: bool = False


class StatusReply(BaseModel):
    seq: int
    latency_ns: int
    fault_flags: int
    state: MachineState
    safe_stop_latched: bool
    accepted: bool
    message: str


class Incident(BaseModel):
    id: Optional[int] = None
    ts_ns: int
    event_type: str
    fault_flags: int
    state: MachineState
    temperature_c: float
    vibration_rms: float
    heartbeat_age_ms: int
    latency_ns: Optional[int] = None
    detail: str = ""
    operator_id: Optional[str] = None


class LatencyStats(BaseModel):
    count: int
    median_ns: float
    p95_ns: float
    p99_ns: float
    max_ns: float
    source: str = "HOST_SIM"


class RecoveryRecommendation(BaseModel):
    fault_flags: int
    steps: list[str]
    requires_supervisor: bool
    ai_generated: bool
    fallback_rule_based: bool
    caution: str = (
        "Advisory only. Native QNX fault response is authoritative and "
        "cannot be overridden by the AI advisor."
    )


class OperatorCheck(BaseModel):
    operator_id: str
    qualified: bool
    roles: list[str]
    can_reset: bool
    can_inject: bool


class ArchitectureInfo(BaseModel):
    protocol_version: int = PROTOCOL_VERSION
    layers: list[dict]
    execution_mode: str
    qnx_sdp_available: bool
    notes: list[str]
