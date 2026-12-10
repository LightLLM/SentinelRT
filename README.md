# SentinelRT

Industrial real-time fault detection and recovery for robotic manufacturing cells.

Built for the [QNX Everywhere Hackathon](https://qnx.devpost.com).  
**Demonstration only — not a certified industrial safety system.**

## Features

- QNX-oriented C engine using message passing, timer pulses, and latched safe-stop
- Host protocol simulator (`HOST_SIM`) when QNX SDP is unavailable
- FastAPI + SQLite + WebSockets backend
- React/TypeScript industrial mission-control dashboard
- Fault injection, incident replay/export, latency percentiles, AI outage fallback
- AI advisor never overrides the native fault response

## Quick start (Windows / host)

### Prerequisites

- Python 3.11+
- Node.js 20+
- Optional: QNX SDP 8.0 for native cross-compile

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8080
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173

### Tests

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
pytest tests/ -v
```

## QNX native build

```bash
# After sourcing QNX SDP 8.0 environment:
cd qnx && make qnx
```

See `docs/QNX_EVIDENCE.md`. Without SDP, use `make host` for a host demo binary (non-QNX).

## Execution modes

| Mode | Meaning |
|------|---------|
| `NATIVE_QNX` | Running on QNX 8.0 target |
| `HOST_SIM` | Protocol-compatible simulator on the development host |

Latency charts always show their measurement source. Values are never fabricated.

## Vercel

The **frontend** can deploy to Vercel as a static Vite build. The **FastAPI backend** is not a static site — deploy it separately (or keep it local) and set:

```
VITE_API_URL=https://your-api.example.com
VITE_WS_URL=wss://your-api.example.com/ws/telemetry
```

`vercel.json` is included for the frontend. Do not expect the Python API to run on Vercel serverless without additional adapters.

## Operators (demo)

| ID | Role | Reset |
|----|------|-------|
| `op-demo` | Operator | No |
| `sup-alice` | Supervisor | Yes (with approval) |

Supervisor token path is demo-only (`0xA11CED00`).

## Docs

- `docs/ARCHITECTURE.md`
- `docs/QNX_EVIDENCE.md`
- `docs/DEMO_SCRIPT.md`
- `docs/DEVPOST.md` (draft — do not submit without approval)
- `docs/QNX_TUTORIAL.md` (bonus tutorial draft)
- `BUILD_STATUS.md`

## License

Proposed MIT (`LICENSE`) — pending owner approval before public release.
