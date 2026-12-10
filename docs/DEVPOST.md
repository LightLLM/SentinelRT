# Devpost Project Description (Draft — do not submit without owner approval)

## Name

SentinelRT — Immediate Real-Time Fault Detection & Recovery for Industrial Cells

## Tagline

QNX-native fault latching with an operator mission-control dashboard — AI advises, never overrides.

## Inspiration

Industrial cells need deterministic fault response even when dashboards, networks, or AI services fail. QNX message passing and timer pulses are a natural fit for watchdog-driven monitoring.

## What it does

- Monitors simulated robot telemetry (temperature, vibration, heartbeat)
- Detects overtemp, excessive vibration, heartbeat loss (including concurrent faults)
- Latches a simulated safe-stop with authorized supervisor reset
- Streams live status over WebSockets to an industrial dashboard
- Records incidents, latency percentiles, and recovery recommendations
- Demonstrates AI outage and bridge-disconnect resilience

## How we built it

- C engine targeting QNX 8.0 IPC (`ChannelCreate`, `MsgSend`/`MsgReceive`/`MsgReply`, timer pulses)
- FastAPI + SQLite bridge with host simulator when SDP is unavailable
- React + TypeScript + Vite mission-control UI
- Pytest coverage for fault, auth, AI fallback, and API paths

## Challenges

QNX SDP 8.0 was not available on the build host during initial development; we shipped clearly labeled `HOST_SIM` execution while keeping native sources ready for cross-compile.

## Accomplishments

End-to-end demo path: inject → latch → deny unauthorized reset → supervisor recovery → analytics + export.

## What we learned

Separating authoritative real-time control from advisory AI clarifies both safety storytelling and architecture.

## What's next

Cross-compile with SDP 8.0, run on QEMU QNX target, publish native IPC latency evidence, optional tutorial for the bonus prize.

## Built with

QNX Neutrino (target), C, Python, FastAPI, SQLite, React, TypeScript, Vite, Recharts

## Try it

See README.md for local install. Do not submit until owner approval.
