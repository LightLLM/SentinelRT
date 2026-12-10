"""SQLite incident store."""
from __future__ import annotations

import os
import aiosqlite
from pathlib import Path
from typing import Optional

from .protocol import Incident, MachineState

DEFAULT_DB = Path(
    os.environ.get(
        "SENTINEL_DB",
        str(Path(__file__).resolve().parent.parent / "data" / "sentinel.db"),
    )
)


SCHEMA = """
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts_ns INTEGER NOT NULL,
    event_type TEXT NOT NULL,
    fault_flags INTEGER NOT NULL,
    state INTEGER NOT NULL,
    temperature_c REAL NOT NULL,
    vibration_rms REAL NOT NULL,
    heartbeat_age_ms INTEGER NOT NULL,
    latency_ns INTEGER,
    detail TEXT,
    operator_id TEXT
);
CREATE INDEX IF NOT EXISTS idx_incidents_ts ON incidents(ts_ns);
"""


class IncidentStore:
    def __init__(self, path: Path = DEFAULT_DB) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    async def init(self) -> None:
        async with aiosqlite.connect(self.path) as db:
            await db.executescript(SCHEMA)
            await db.commit()

    async def add(self, incident: Incident) -> int:
        async with aiosqlite.connect(self.path, timeout=30.0) as db:
            await db.execute("PRAGMA journal_mode=WAL")
            cur = await db.execute(
                """
                INSERT INTO incidents (
                    ts_ns, event_type, fault_flags, state, temperature_c,
                    vibration_rms, heartbeat_age_ms, latency_ns, detail, operator_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    incident.ts_ns,
                    incident.event_type,
                    incident.fault_flags,
                    int(incident.state),
                    incident.temperature_c,
                    incident.vibration_rms,
                    incident.heartbeat_age_ms,
                    incident.latency_ns,
                    incident.detail,
                    incident.operator_id,
                ),
            )
            await db.commit()
            return int(cur.lastrowid)

    async def list_recent(self, limit: int = 100) -> list[Incident]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                "SELECT * FROM incidents ORDER BY id DESC LIMIT ?", (limit,)
            )
            rows = await cur.fetchall()
        return [
            Incident(
                id=r["id"],
                ts_ns=r["ts_ns"],
                event_type=r["event_type"],
                fault_flags=r["fault_flags"],
                state=MachineState(r["state"]),
                temperature_c=r["temperature_c"],
                vibration_rms=r["vibration_rms"],
                heartbeat_age_ms=r["heartbeat_age_ms"],
                latency_ns=r["latency_ns"],
                detail=r["detail"] or "",
                operator_id=r["operator_id"],
            )
            for r in rows
        ]

    async def get(self, incident_id: int) -> Optional[Incident]:
        async with aiosqlite.connect(self.path) as db:
            db.row_factory = aiosqlite.Row
            cur = await db.execute(
                "SELECT * FROM incidents WHERE id = ?", (incident_id,)
            )
            r = await cur.fetchone()
        if not r:
            return None
        return Incident(
            id=r["id"],
            ts_ns=r["ts_ns"],
            event_type=r["event_type"],
            fault_flags=r["fault_flags"],
            state=MachineState(r["state"]),
            temperature_c=r["temperature_c"],
            vibration_rms=r["vibration_rms"],
            heartbeat_age_ms=r["heartbeat_age_ms"],
            latency_ns=r["latency_ns"],
            detail=r["detail"] or "",
            operator_id=r["operator_id"],
        )
