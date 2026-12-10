# SentinelRT

Industrial real-time fault detection and recovery for robotic manufacturing cells.

Built for the [QNX Everywhere Hackathon](https://qnx.devpost.com).  
**Demonstration only — not a certified industrial safety system.**

**Public repo:** https://github.com/LightLLM/SentinelRT

## Execution modes

| Mode | Meaning |
|------|---------|
| `HOST_SIM` | Protocol-compatible simulator on the development host |
| `NATIVE_QNX` | Live handshake with the native QNX engine succeeded |
| `DISCONNECTED` | Native endpoint configured/expected but heartbeat stale/missing |

The dashboard **never** shows `NATIVE_QNX` from an environment variable alone.

## 1) Quick start — host simulation

### Prerequisites

- Python 3.11+
- Node.js 20+

### Backend (API on port **8080** — 8000 often taken by Splunk)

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

Or use `scripts/start-backend.ps1` and `scripts/start-frontend.ps1`.

## 2) Native QNX execution

**Current status:** blocked until QNX SDP 8.0 is installed. See `docs/QNX_INSTALL_OWNER_STEPS.md`.

Once SDP env is sourced (Linux example):

```bash
source ~/qnx800/qnxsdp-env.sh
cd qnx
make check-env
make qnx          # out/sentinel_rt_qnx
make client       # out/sentinel_rt_client
# Deploy both to QNX target (QEMU QSTI on Ubuntu 22.04/24.04 or hardware)
./sentinel_rt_qnx &
./sentinel_rt_client 200
```

Default architecture flag: `-Vgcc_ntox86_64` (QEMU x86_64 Quick Start). Override with `QNX_VFLAG=...` if your target differs.

## 3) Automated testing

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
cd ..
pytest tests/ -v
```

Live API tests require the backend on http://127.0.0.1:8080 (auto-skip if down).

## 4) Dashboard integration notes

- REST: `/api/telemetry`, `/api/command`, `/api/faults/*`, `/api/recovery`, `/api/analytics/latency`
- WebSocket: `/ws/telemetry`
- Native handshake probe: `POST /api/native/handshake`
- Production frontend: set `VITE_API_URL` / `VITE_WS_URL` (see `.env.example`)

## 5) Troubleshooting

| Issue | Fix |
|-------|-----|
| Port 8000 busy | Use 8080 (default in scripts) |
| WS reconnecting | Ensure API up; local UI uses `ws://127.0.0.1:8080/ws/telemetry` |
| Still HOST_SIM | Expected without live native handshake |
| `qcc` missing | Install SDP; source env; see install doc |

## Docs

- `docs/SUBMISSION_READINESS.md` — compliance matrix
- `docs/QNX_EVIDENCE.md` / `docs/native-test-results/` — native evidence (honest empties if blocked)
- `docs/QNX_TUTORIAL.md` — bonus tutorial
- `docs/DEVPOST_FINAL.md` — update package for **existing** Devpost project
- `docs/OWNER_APPROVALS.md` — gates requiring you
- `BUILD_STATUS.md`

## License

Proposed MIT in `LICENSE` — **owner approval required** before treating as final grant. See `THIRD_PARTY_NOTICES.md` and `SECURITY.md`.

## Operators (demo)

| ID | Reset |
|----|-------|
| `op-demo` | No |
| `sup-alice` | Yes (with approval) |
