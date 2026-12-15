# Test results

**Last full run:** 2026-12-14  

```
31 passed, 2 warnings in ~10s
```

- Unit/API: `tests/test_engine.py`, `tests/test_api.py`  
- Live E2E: `tests/test_e2e_live.py` (requires API on `:8080`)  
- Native QNX: `docs/native-test-results/` (QEMU QSTI — separate from pytest)

Mode for dashboard/API tests: **HOST_SIM**.  
Native MsgSend path: verified independently on QNX target.
