# SentinelRT Architecture

## Overview

SentinelRT detects industrial robot cell faults in real time and latches a simulated safe-stop. A FastAPI bridge streams telemetry to an operator dashboard. An AI/recovery advisor is **advisory only** and cannot override the native fault response.

```
┌────────────────────┐     IPC / pulses      ┌─────────────────────┐
│  QNX Native Engine │◄─────────────────────►│  Telemetry Bridge   │
│  (qnx/ C sources)  │   HOST_SIM protocol   │  (engine_sim.py)    │
└─────────┬──────────┘                       └──────────┬──────────┘
          │ authoritative fault latch                    │
          ▼                                              ▼
   Safe-stop latched                          FastAPI + SQLite + WS
                                                     │
                                                     ▼
                                          React Mission Control UI
```

## Layers

1. **QNX native engine** (`qnx/`) — `ChannelCreate`, `ConnectAttach`, `MsgSend`/`MsgReceive`/`MsgReply`, timer-pulse watchdog, monotonic latency, fault FSM, latched safe-stop.
2. **Host simulator** (`backend/app/engine_sim.py`) — protocol-compatible stand-in when SDP is unavailable. Always labeled `HOST_SIM`.
3. **Backend** — REST + WebSocket, incidents, latency analytics, operator checks, offline rule-based AI fallback.
4. **Frontend** — industrial mission-control dashboard.

## Fault model

| Flag | Bit | Trigger |
|------|-----|---------|
| Overtemperature | 0 | temp ≥ limit |
| Excessive vibration | 1 | RMS ≥ limit |
| Heartbeat loss | 2 | age ≥ timeout |

Faults transition `RUNNING → FAULT → SAFE_STOP` (latched). Reset requires cleared faults **and** supervisor authorization token.

## Safety disclaimer

This project is a **hackathon demonstration**. It is **not** a certified industrial safety system and must not be deployed as a SIL-rated safety controller.
