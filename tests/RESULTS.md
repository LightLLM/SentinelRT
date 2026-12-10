# Test Results

**Date:** 2026-12-09  
**Host:** Windows 10 / Python 3.11.15  
**Mode:** HOST_SIM (QNX SDP not installed)

## Automated suite

```
31 passed in ~13s
```

| Suite | Count | Status |
|-------|------:|--------|
| Unit / engine (`test_engine.py`) | 11 | PASSED |
| API TestClient (`test_api.py`) | 9 | PASSED |
| Live E2E (`test_e2e_live.py`) | 11 | PASSED |

Covered: normal operation, overtemp, vibration, heartbeat, concurrent faults, unauthorized reset, recovery after clearance, AI outage fallback, bridge disconnect, operator qualification, latency analytics (non-fabricated), export, architecture.

Native QNX IPC timing tests: **NOT RUN** — SDP blocker documented in BUILD_STATUS.md.

## Browser E2E (manual + screenshots)

| Scenario | Result | Screenshot |
|----------|--------|------------|
| Healthy RUNNING + live WS | Verified | `docs/screenshots/e2e-01-running.png` |
| Overtemp → SAFE_STOP latch | Verified | `docs/screenshots/e2e-02-overtemp-safe-stop.png` |
| Unauthorized reset denied | Verified (timeline `reset_denied`) | `docs/screenshots/e2e-03-unauthorized-reset.png` |
| Clear + supervisor reset → IDLE | Verified | `docs/screenshots/e2e-04-recovered.png` |
| Concurrent faults (all 3) | Verified | `docs/screenshots/e2e-05-concurrent-faults.png` |
| AI outage → rule-based fallback | Verified (`AI FALLBACK`) | `docs/screenshots/e2e-06-ai-outage.png` |
