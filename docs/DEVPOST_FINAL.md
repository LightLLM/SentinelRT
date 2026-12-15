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

- Cell telemetry (temperature, vibration, heartbeat)
- Fault detect + safe-stop latch on QNX Neutrino IPC
- Supervisor-gated reset; unauthorized reset denied
- FastAPI + WebSocket mission-control dashboard
- AI recovery **advisory only** (offline rule fallback)
- HOST_SIM / NATIVE_QNX / DISCONNECTED modes — NATIVE only after live handshake

## How we built it

**QNX C engine (`qnx/`):**

- `name_attach` / `name_open`
- `MsgSend` / `MsgReceive` / `MsgReply` with length checks
- `timer_create(CLOCK_MONOTONIC)` + `SIGEV_PULSE_INIT` watchdog pulses
- Bounded receive via `TimerTimeout` / `_NTO_TIMEOUT_RECEIVE`
- Auth-gated START/RESET/thresholds/shutdown

**Host stack:** FastAPI, SQLite, React/Vite dashboard, Pytest.  
**Target:** QNX SDP 8.0 QSTI under QEMU (virtualized — labeled as such).

## Verified vs not

| Claim | Status |
|-------|--------|
| Host automated tests | **Verified: 31 passed** |
| Frontend + Vercel demo | **Verified** — https://sentinelrt.vercel.app |
| Native SDP compile (`qcc`) | **Verified** — SDP 8.0 @ `C:\Users\mnisa\qnx800` |
| Native QEMU MsgSend/MsgReceive | **Verified** — handshake `NATIVE_QNX protocol=1` |
| Native IPC latency (n=200) | **Verified** — median ~1.8–2.9 µs (QEMU; not physical WCET) |
| Native fault matrix + unauth reset | **Verified** — see `docs/native-test-results/native-fault-tests.log` |
| Physical hardware | **Not claimed** — QEMU QSTI only |
| YouTube / Devpost click-submit | **Owner gate** |

## Built with

C (QNX Neutrino APIs), QNX SDP 8.0, QEMU, Python, FastAPI, SQLite, React, TypeScript, Vite, Recharts, Pytest

## Links

- Repo: https://github.com/LightLLM/SentinelRT
- Live demo: https://sentinelrt.vercel.app
- Tutorial: https://github.com/LightLLM/SentinelRT/blob/main/docs/QNX_TUTORIAL.md
- Native evidence: `docs/native-test-results/`
- YouTube: _pending owner upload_

## AI tools disclosure

Substantial implementation/docs/testing assistance via Cursor / AI coding agents. Owner retains license, eligibility, and submission authority.

## Challenges / limitations (honest)

Native proof runs on **QEMU virtualized QSTI**, not physical boards. Do not present QEMU latencies as certified WCET. Screen/graphics stack is disabled in headless QEMU (expected).

## What's next

Owner: approve MIT, record YouTube, submit Devpost before deadline.
