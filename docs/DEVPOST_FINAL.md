# Devpost Update Package — Existing Project Only

**Do not create a new Devpost project.**  
**Do not submit without owner approval.**  
Existing draft: https://devpost.com/software/sentinelrt-real-time-industrial-fault-recovery

## Final project title

SentinelRT — Real-Time Industrial Fault Detection & Recovery on QNX

## Tagline

QNX-native fault latching for robotic cells — the advisor recommends, the microkernel decides.

## Recommended category

Robotics & Medical

## Inspiration

Industrial cells still need deterministic stop behavior when dashboards, networks, or AI services fail. QNX message passing and timer pulses are a natural fit for watchdog-driven monitoring that stays authoritative.

## What it does

- Monitors cell telemetry (temperature, vibration, heartbeat)
- Detects overtemperature, excessive vibration, heartbeat loss (including concurrent faults)
- Latches a **simulated** safe-stop until supervisor-authorized reset
- Streams live status over WebSockets to an industrial mission-control dashboard
- Records incidents, HOST_SIM latency percentiles, and recovery recommendations
- Demonstrates AI outage and bridge-disconnect resilience
- Keeps AI advisory **non-authoritative**

## How we built it

- C engine targeting QNX 8.0: `name_attach` / ChannelCreate, MsgSend/MsgReceive/MsgReply, `timer_create` + `SIGEV_PULSE_INIT`, `CLOCK_MONOTONIC`
- FastAPI + SQLite bridge with HOST_SIM when SDP is unavailable
- Native handshake policy: dashboard never shows `NATIVE_QNX` without a live engine handshake
- React + TypeScript + Vite mission-control UI
- Pytest unit, API, and live E2E suites (31 passed on host, independently re-run)

## Verified QNX evidence (honest)

- **Source implementation:** present under `qnx/`
- **Native runtime on SDP 8.0 / QEMU:** **not yet verified** — SDP not installed on build host as of 2026-12-09
- Install path documented in `docs/QNX_INSTALL_OWNER_STEPS.md`
- Evidence placeholders (non-fabricated): `docs/native-test-results/`

## Actual benchmark results

- HOST_SIM command latencies: measured on Windows host; labeled `HOST_SIM` in UI/API
- NATIVE_QNX IPC latency CSV: **empty / BLOCKED** until target runs `sentinel_rt_client`

## Challenges

Obtaining and installing QNX SDP 8.0 (myQNX license + Software Center) on the competition workstation became the critical path for native proof. Host simulation was completed first so judges can still exercise the full operator workflow.

## Accomplishments

End-to-end operator demo: inject → latch → deny unauthorized reset → supervisor recovery → analytics + export, with 31 automated host tests and Chrome-verified screenshots.

## What we learned

Separating authoritative real-time control from advisory AI clarifies both architecture and judging narrative. Explicit execution modes (`HOST_SIM` / `NATIVE_QNX` / `DISCONNECTED`) prevent accidental over-claiming.

## What's next

1. Install SDP 8.0 + QSTI QEMU (Ubuntu 22.04/24.04)
2. Cross-compile, deploy, capture native IPC/watchdog/fault logs
3. Wire verified native bridge transport
4. Record <3 minute YouTube demo after native evidence exists (owner upload)

## Built with

QNX Neutrino (target sources), C, Python, FastAPI, SQLite, React, TypeScript, Vite, Recharts, Pytest

## Links

- Public repository: https://github.com/LightLLM/SentinelRT
- Tutorial (bonus field): https://github.com/LightLLM/SentinelRT/blob/main/docs/QNX_TUTORIAL.md
- YouTube: _pending owner recording/upload_
- Try it: follow README host simulation quick start

## AI development tools disclosure

Substantial assistance from Cursor / AI coding agents was used for implementation, testing, documentation, and submission packaging. Human owner retains approval authority for license, Devpost declarations, and public uploads.

## Remaining limitations

- Native QNX execution not verified on this host yet
- Simulated safe-stop is **not** a certified safety function
- Demo auth token is not production security
- Public hosted demo optional and not required if local video + GitHub suffice
