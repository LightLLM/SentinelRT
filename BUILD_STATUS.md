# SentinelRT — Build Status

**Last updated:** 2026-12-09  
**Git:** push after this compliance cycle (see `git log -1`)  
**Competition:** [QNX Everywhere Hackathon](https://qnx.devpost.com)  
**Deadline:** 2026-12-15 11:00 AM PT | **Internal target:** 2026-12-13

## Environment detection

| Tool | Status |
|------|--------|
| Python 3.11 / Node 24 / gh | Available |
| WSL2 Ubuntu | Present |
| QNX SDP 8.0 / `qcc` | **MISSING** (Windows + WSL) |
| QEMU | **MISSING** on Windows PATH |
| API port | **8080** (8000 = Splunk) |

## Host verification (re-run)

- Command: `backend\.venv\Scripts\python.exe -m pytest tests/ -v`
- Result: **31 passed** — log: `docs/native-test-results/host-pytest-rerun.log`

## Native QNX

| Item | Status |
|------|--------|
| Source IPC/watchdog/fault latch | Implemented (hardened 2026-12-09) |
| Cross-compile | **BLOCKED** |
| Target execution | **BLOCKED** |
| Evidence dir | `docs/native-test-results/` (honest NOT RUN / BLOCKED files) |

Owner install steps: `docs/QNX_INSTALL_OWNER_STEPS.md`

## Submission

- Matrix: `docs/SUBMISSION_READINESS.md` → **NOT READY** for final submit (native + owner gates)
- Devpost package (existing project only): `docs/DEVPOST_FINAL.md`
- Approvals: `docs/OWNER_APPROVALS.md`

## Local URLs

- Dashboard: http://127.0.0.1:5173  
- API: http://127.0.0.1:8080/api/health  
