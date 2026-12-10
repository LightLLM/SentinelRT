# SentinelRT — Build Status

**Last updated:** 2026-12-09  
**Competition:** [QNX Everywhere Hackathon](https://qnx.devpost.com)  
**Deadline:** 2026-12-15 11:00 AM PT | **Internal target:** 2026-12-13

## Environment detection

| Tool | Status |
|------|--------|
| Python 3.11 | Available |
| Node.js 24 / npm 11 | Available |
| Git / GitHub CLI | Available (`gh` authenticated as LightLLM) |
| QNX SDP 8.0 / `qcc` | **Not installed on host PATH** |
| QEMU QNX target | **Not available** |
| Port 8000 | Occupied by Splunk — API uses **8080** |

**Blocker:** Native QNX cross-compile and virtual-target execution require QNX SDP 8.0. Host-side simulation mirrors the same IPC/fault protocol and is clearly labeled. Native sources under `qnx/` use real QNX message-passing APIs (`ChannelCreate`, `ConnectAttach`, `MsgSend`/`MsgReceive`/`MsgReply`, timer pulses).

## Completed

- [x] Repository initialized
- [x] Project scaffold (QNX engine, FastAPI backend, React dashboard)
- [x] Host-side QNX protocol simulator (telemetry, faults, safe-stop, reset)
- [x] FastAPI + SQLite + WebSockets backend (port 8080)
- [x] React/Vite industrial mission-control dashboard
- [x] Automated pytest suite — **20 passed** (HOST_SIM)
- [x] Competition docs (README, architecture, Devpost draft, demo script, tutorial)
- [x] Browser QA: live WS, overtemp → SAFE_STOP, recovery recommendations, architecture panel
- [x] Frontend production build (`npm run build`)

## Verified tests

- Automated suite: **31/31 passed** (unit + API + live E2E) — `tests/RESULTS.md`
- Browser E2E screenshots: running, overtemp SAFE_STOP, unauthorized reset, recovery, concurrent faults, AI outage — `docs/screenshots/e2e-*.png`
- Native QNX binary execution: **NOT VERIFIED** (SDP missing)

## Outstanding blockers

1. Install QNX SDP 8.0 + QEMU target to cross-compile and measure native latency.
2. Optional Vercel: frontend-only deploy possible; needs separately hosted API + `VITE_API_URL` / `VITE_WS_URL`.

## Execution mode labels

| Mode | Meaning |
|------|---------|
| `NATIVE_QNX` | Running on QNX 8.0 target via SDP toolchain |
| `HOST_SIM` | Protocol-compatible simulator on Windows/Linux host |

## Local URLs

- Dashboard: http://127.0.0.1:5173
- API: http://127.0.0.1:8080/api/health
