"""
Native QNX bridge adapter.

NATIVE_QNX mode is granted only after a successful live handshake with the
engine (MsgSend HANDSHAKE / equivalent transport). Environment variables alone
never flip the dashboard to NATIVE_QNX.

Current host status: SDP unavailable — adapter remains DISCONNECTED / HOST_SIM.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class ExecutionMode(str, Enum):
    HOST_SIM = "HOST_SIM"
    NATIVE_QNX = "NATIVE_QNX"
    DISCONNECTED = "DISCONNECTED"


@dataclass
class NativeHandshake:
    ok: bool
    mode: ExecutionMode
    detail: str
    protocol_version: Optional[int] = None
    last_heartbeat_mono_ns: Optional[int] = None
    stale: bool = True


class NativeBridge:
    """Attempts attachment to a live QNX engine; never pretends success."""

    def __init__(self) -> None:
        self._mode = ExecutionMode.HOST_SIM
        self._last_ok_ns: Optional[int] = None
        self._detail = "defaulting to HOST_SIM — no successful native handshake"
        self._stale_after_ns = 1_000_000_000  # 1s without heartbeat => stale
        # Optional future transport endpoint (TCP/serial/SSH) — unset means unavailable
        self.endpoint = os.environ.get("SENTINEL_NATIVE_ENDPOINT", "").strip()

    @property
    def mode(self) -> ExecutionMode:
        return self._mode

    def attempt_handshake(self) -> NativeHandshake:
        """
        Perform a real handshake if a native endpoint is configured and reachable.
        Until SDP + target exist, this intentionally returns non-NATIVE modes.
        """
        if not self.endpoint:
            self._mode = ExecutionMode.HOST_SIM
            self._detail = (
                "SENTINEL_NATIVE_ENDPOINT unset; using HOST_SIM. "
                "NATIVE_QNX requires live engine handshake after SDP install."
            )
            return NativeHandshake(False, self._mode, self._detail, stale=True)

        # Placeholder for future TCP/SSH bridge to QNX name channel proxy.
        # Do not mark NATIVE_QNX without an actual successful reply payload.
        self._mode = ExecutionMode.DISCONNECTED
        self._detail = (
            f"endpoint configured ({self.endpoint}) but native transport not "
            "verified on this host — refusing NATIVE_QNX claim"
        )
        return NativeHandshake(False, self._mode, self._detail, stale=True)

    def note_heartbeat(self) -> None:
        self._last_ok_ns = time.perf_counter_ns()
        self._mode = ExecutionMode.NATIVE_QNX
        self._detail = "live heartbeat"

    def evaluate_staleness(self) -> NativeHandshake:
        if self._mode != ExecutionMode.NATIVE_QNX or self._last_ok_ns is None:
            return self.attempt_handshake()
        age = time.perf_counter_ns() - self._last_ok_ns
        stale = age > self._stale_after_ns
        if stale:
            self._mode = ExecutionMode.DISCONNECTED
            self._detail = f"native heartbeat stale after {age} ns"
        return NativeHandshake(
            ok=not stale,
            mode=self._mode,
            detail=self._detail,
            last_heartbeat_mono_ns=self._last_ok_ns,
            stale=stale,
        )


native_bridge = NativeBridge()
