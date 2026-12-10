# Test Results

**Date:** 2026-12-09  
**Host:** Windows 10 / Python 3.11.15  
**Mode:** HOST_SIM (QNX SDP not installed)

## Automated suite (independent re-run)

```
31 passed in ~11–14s
```

Log: `docs/native-test-results/host-pytest-rerun.log` (earlier full verbose run also 31 passed).

| Suite | Count | Status |
|-------|------:|--------|
| Unit / engine | 11 | PASSED |
| API TestClient | 9 | PASSED |
| Live E2E (API :8080) | 11 | PASSED when API up; skip if down |

Native QNX IPC timing tests: **NOT RUN** — SDP blocker (`docs/native-test-results/validation-summary.md`).

## Browser E2E screenshots

See `docs/screenshots/e2e-01-running.png` … `e2e-06-ai-outage.png` (HOST_SIM).
