# SentinelRT

Industrial real-time fault detection and recovery for robotic manufacturing cells.

Built for the [QNX Everywhere Hackathon](https://qnx.devpost.com).  
**Demonstration only — not a certified industrial safety system.**

| | |
|---|---|
| **GitHub** | https://github.com/LightLLM/SentinelRT |
| **Live demo** | https://sentinelrt.vercel.app |
| **Status** | Host **31/31** tests · Native **QNX 8.0 on QEMU QSTI** verified · Vercel healthy |

## What you get

1. **QNX C engine** (`qnx/`) — `name_attach`, MsgSend/Receive/Reply, CLOCK_MONOTONIC watchdog pulses, auth-gated reset, SAFE_STOP latch  
2. **FastAPI + SQLite + WebSocket** mission backend (`backend/`)  
3. **React/Vite dashboard** (`frontend/`) — live telemetry, fault inject, recovery  
4. **HOST_SIM** for demos without a target; **NATIVE_QNX** only after a live handshake  

## Execution modes

| Mode | Meaning |
|------|---------|
| `HOST_SIM` | Protocol-compatible simulator on the development host |
| `NATIVE_QNX` | Live handshake with the native QNX engine succeeded |
| `DISCONNECTED` | Native endpoint expected but heartbeat stale/missing |

The dashboard **never** shows `NATIVE_QNX` from an environment variable alone.

## 1) Quick start — host simulation

### Prerequisites

- Python 3.11+
- Node.js 20+

### Backend (API on port **8080**)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8080
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173

## 2) Native QNX (verified on this project)

**Verified:** SDP 8.0 `qcc` cross-compile + run on **QEMU QSTI** (virtualized — not physical WCET).

Evidence: `docs/native-test-results/` (handshake, fault matrix, latency CSV).

```powershell
# After SDP install + qnxsdp-env
cd qnx
# Windows: call %USERPROFILE%\qnx800\qnxsdp-env.bat then:
qcc -Vgcc_ntox86_64 -O2 -Wall -Wextra -Iinclude src/*.c ... -lm -o out/sentinel_rt_qnx
# Deploy to QNX target, then:
./sentinel_rt_qnx &
./sentinel_rt_client 200
./sentinel_rt_client fault
```

Windows QEMU helper: `scripts/run_qnx_qemu_windows.ps1`  
Install notes: `docs/QNX_INSTALL_OWNER_STEPS.md`  
Tutorial: `docs/QNX_TUTORIAL.md`

## 3) Automated testing

```powershell
backend\.venv\Scripts\python.exe -m pytest tests/ -v
```

Expect **31 passed**. Live E2E needs API on `:8080`.

## 4) Gaps / next improvements

See **`docs/GAPS_AND_ROADMAP.md`** for honest remaining work (dashboard↔native bridge wiring, physical HW, YouTube/Devpost owner gates, polish).

## Docs

- `docs/SUBMISSION_READINESS.md` — compliance matrix  
- `docs/DEVPOST_FINAL.md` — Devpost copy package  
- `docs/DEMO_SCRIPT_165s.md` — video script  
- `docs/OWNER_APPROVALS.md` — owner-only gates  
- `docs/native-test-results/VIDEO_READY_CHECKLIST.md`  

## License

Proposed MIT in `LICENSE` — **owner approval required** before treating as final grant.

## Operators (demo)

| ID | Reset |
|----|-------|
| `op-demo` | No |
| `sup-alice` | Yes (with approval) |
