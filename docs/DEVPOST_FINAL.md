# Devpost Update Package — EXISTING Project Only

**Do not create a new Devpost project. Do not submit without owner approval.**  
Existing: https://devpost.com/software/sentinelrt-real-time-industrial-fault-recovery

Reconciled to evidence as of **2026-12-14**.

## Title

SentinelRT — Real-Time Industrial Fault Detection & Recovery on QNX

## Tagline

QNX message-passing fault latch for robotic cells — the advisor recommends, the microkernel decides.

## Category

Robotics & Medical

## Inspiration

Industrial cells need deterministic stop behavior when dashboards, networks, or AI services fail.

## What it does

- Simulated cell telemetry (temperature, vibration, heartbeat)
- Fault detect + **simulated** safe-stop latch
- Supervisor-gated reset; unauthorized reset denied
- FastAPI + WebSocket mission-control dashboard
- AI recovery **advisory only** (offline rule fallback)
- HOST_SIM / NATIVE_QNX / DISCONNECTED modes — NATIVE only after live handshake

## How we built it

**QNX-oriented C engine (sources under `qnx/`):**

- `name_attach` / `name_open`
- `MsgSend` / `MsgReceive` / `MsgReply` with length checks
- `timer_create(CLOCK_MONOTONIC)` + `SIGEV_PULSE_INIT` watchdog pulses
- Bounded receive via `TimerTimeout` / `_NTO_TIMEOUT_RECEIVE`
- Auth-gated START/RESET/thresholds/shutdown

**Host stack:** FastAPI, SQLite, React/Vite dashboard, Pytest.

## Verified vs not

| Claim | Status |
|-------|--------|
| Host automated tests | **Verified 2026-12-14: 31 passed, 0 skipped** |
| Frontend production build | Verified |
| Native SDP compile on competition host | **Not verified — SDP not installed** |
| Native QEMU IPC benchmarks | **Not verified** |
| Public Vercel API | **Currently failing (500)** — local demo works |

## Built with

C (QNX Neutrino APIs), Python, FastAPI, SQLite, React, TypeScript, Vite, Recharts, Pytest

## Links

- Repo: https://github.com/LightLLM/SentinelRT
- Tutorial: https://github.com/LightLLM/SentinelRT/blob/main/docs/QNX_TUTORIAL.md
- YouTube: _pending owner upload_
- Try locally: README host simulation (port 8080)

## AI tools disclosure

Substantial implementation/docs/testing assistance via Cursor / AI coding agents. Owner retains license, eligibility, and submission authority.

## Challenges / limitations (honest)

QNX Everywhere SDP install (license + toolchain + QEMU QSTI on Ubuntu) blocked native runtime proof on the Windows build host. Host simulation and dashboard workflows were completed and tested. Do not present HOST_SIM latencies as native QNX WCET.

## What's next

Install SDP → `make qnx` → QEMU run → capture `docs/native-test-results/` → YouTube → Devpost submit.
