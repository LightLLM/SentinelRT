"""
Host-side QNX protocol simulator.

Mirrors qnx/src fault detection, safe-stop latch, and reset authorization.
Labeled HOST_SIM — not native QNX execution.
"""
from __future__ import annotations

import math
import threading
import time
from collections import deque
from typing import Deque, Optional

from .protocol import (
    FAULT_HEARTBEAT_LOSS,
    FAULT_NONE,
    FAULT_OVERTEMP,
    FAULT_VIBRATION,
    SUPERVISOR_TOKEN,
    MachineState,
    StatusReply,
    Telemetry,
    Thresholds,
)


def _mono_ns() -> int:
    return time.perf_counter_ns()


class QnxEngineSim:
    """Deterministic fault-state machine with measured host-side latency."""

    def __init__(self, cell_name: str = "CELL-A1") -> None:
        self._lock = threading.RLock()
        self.cell_name = cell_name
        self.thresholds = Thresholds()
        self.seq = 0
        self.temperature_c = 42.0
        self.vibration_rms = 0.8
        self.heartbeat_age_ms = 0
        self.fault_flags = FAULT_NONE
        self.state = MachineState.IDLE
        self.safe_stop_latched = False
        self._phase = 0.0
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self.latency_samples: Deque[int] = deque(maxlen=5000)
        self.bridge_connected = True
        self.ai_available = True
        self.execution_mode = "HOST_SIM"
        self.telemetry_stale = False
        self._hb_fail = False
        self._force_temp: Optional[float] = None
        self._force_vib: Optional[float] = None

    def start_loop(self, period_s: float = 0.05) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(
            target=self._loop, args=(period_s,), daemon=True, name="srt-engine"
        )
        self._thread.start()

    def stop_loop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2.0)

    def _loop(self, period_s: float) -> None:
        while not self._stop.is_set():
            t0 = _mono_ns()
            with self._lock:
                self._tick(period_s)
            elapsed = (_mono_ns() - t0) / 1e9
            sleep_for = max(0.0, period_s - elapsed)
            time.sleep(sleep_for)

    def _transition(self, next_state: MachineState) -> None:
        if self.state == next_state:
            return
        if self.safe_stop_latched and next_state not in (
            MachineState.SAFE_STOP,
            MachineState.RECOVERING,
        ):
            if next_state in (MachineState.RUNNING, MachineState.IDLE):
                return
        self.state = next_state

    def _engage_safe_stop(self) -> None:
        self.safe_stop_latched = True
        self._transition(MachineState.SAFE_STOP)
        self._running = False

    def _eval_faults(self) -> None:
        flags = self.fault_flags
        if self.temperature_c >= self.thresholds.temp_limit_c:
            flags |= FAULT_OVERTEMP
        if self.vibration_rms >= self.thresholds.vibration_limit:
            flags |= FAULT_VIBRATION
        if self.heartbeat_age_ms >= self.thresholds.heartbeat_timeout_ms:
            flags |= FAULT_HEARTBEAT_LOSS
        self.fault_flags = flags
        if flags != FAULT_NONE:
            self._transition(MachineState.FAULT)
            self._engage_safe_stop()

    def _tick(self, dt_s: float) -> None:
        if self.safe_stop_latched or self.state == MachineState.SAFE_STOP:
            self.vibration_rms = max(0.1, self.vibration_rms * 0.95)
            self.heartbeat_age_ms += int(dt_s * 1000)
            self.seq += 1
            return

        self._phase += dt_s
        load = 1.0 if self._running else 0.25
        if self._force_temp is not None:
            self.temperature_c = self._force_temp
        else:
            self.temperature_c = 40.0 + 8.0 * load + 2.5 * math.sin(self._phase * 0.35)
        if self._force_vib is not None:
            self.vibration_rms = self._force_vib
        else:
            self.vibration_rms = 0.6 * load + 0.25 * abs(math.sin(self._phase * 2.1))

        if self._hb_fail:
            self.heartbeat_age_ms += int(dt_s * 1000)
        else:
            self.heartbeat_age_ms = 0

        self.seq += 1
        self._eval_faults()

    def snapshot(self) -> Telemetry:
        with self._lock:
            return Telemetry(
                seq=self.seq,
                mono_ns=_mono_ns(),
                temperature_c=round(self.temperature_c, 3),
                vibration_rms=round(self.vibration_rms, 4),
                heartbeat_age_ms=self.heartbeat_age_ms,
                fault_flags=self.fault_flags,
                state=self.state,
                safe_stop_latched=self.safe_stop_latched,
                cell_name=self.cell_name,
                execution_mode=self.execution_mode,
                latency_ns=self.latency_samples[-1] if self.latency_samples else None,
                bridge_connected=self.bridge_connected,
                ai_available=self.ai_available,
            )

    def command(
        self,
        cmd: str,
        fault_mask: int = 0,
        auth_token: int = 0,
        thresholds: Optional[Thresholds] = None,
    ) -> StatusReply:
        t0 = _mono_ns()
        with self._lock:
            accepted = True
            message = "ok"
            try:
                if cmd == "start":
                    if self.safe_stop_latched or self.fault_flags != FAULT_NONE:
                        accepted = False
                        message = "blocked_by_fault"
                    else:
                        self._running = True
                        self._transition(MachineState.RUNNING)
                        message = "started"
                elif cmd == "stop":
                    self._running = False
                    self._transition(MachineState.IDLE)
                    message = "stopped"
                elif cmd == "inject_fault":
                    self._inject(fault_mask)
                    message = "fault_injected"
                elif cmd == "clear_fault":
                    self._clear(fault_mask)
                    message = "fault_cleared"
                elif cmd == "reset":
                    if auth_token != SUPERVISOR_TOKEN:
                        accepted = False
                        message = "reset_denied"
                    elif self.fault_flags != FAULT_NONE:
                        accepted = False
                        message = "faults_remain"
                    else:
                        self.safe_stop_latched = False
                        self._force_temp = None
                        self._force_vib = None
                        self._hb_fail = False
                        self.heartbeat_age_ms = 0
                        self._transition(MachineState.RECOVERING)
                        self._transition(MachineState.IDLE)
                        message = "reset_ok"
                elif cmd == "set_thresholds" and thresholds:
                    self.thresholds = thresholds
                    message = "thresholds_set"
                elif cmd == "set_bridge":
                    self.bridge_connected = bool(fault_mask)
                    message = "bridge_set"
                elif cmd == "set_ai":
                    self.ai_available = bool(fault_mask)
                    message = "ai_set"
                else:
                    accepted = False
                    message = "unknown_cmd"
            finally:
                latency = _mono_ns() - t0
                self.latency_samples.append(latency)

            return StatusReply(
                seq=self.seq,
                latency_ns=latency,
                fault_flags=self.fault_flags,
                state=self.state,
                safe_stop_latched=self.safe_stop_latched,
                accepted=accepted,
                message=message,
            )

    def _inject(self, mask: int) -> None:
        self.fault_flags |= mask
        if mask & FAULT_OVERTEMP:
            self._force_temp = 95.0
            self.temperature_c = 95.0
        if mask & FAULT_VIBRATION:
            self._force_vib = 8.5
            self.vibration_rms = 8.5
        if mask & FAULT_HEARTBEAT_LOSS:
            self._hb_fail = True
            self.heartbeat_age_ms = max(
                self.heartbeat_age_ms, self.thresholds.heartbeat_timeout_ms + 100
            )
        self._transition(MachineState.FAULT)
        self._engage_safe_stop()

    def _clear(self, mask: int) -> None:
        self.fault_flags &= ~mask
        if mask & FAULT_OVERTEMP:
            self._force_temp = None
            if self.temperature_c > 60:
                self.temperature_c = 48.0
        if mask & FAULT_VIBRATION:
            self._force_vib = None
            if self.vibration_rms > 2:
                self.vibration_rms = 0.9
        if mask & FAULT_HEARTBEAT_LOSS:
            self._hb_fail = False
            self.heartbeat_age_ms = 0
