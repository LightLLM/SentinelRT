# Unit / Integration Proof — 2026-12-14

## Automated tests

Command:
```powershell
backend\.venv\Scripts\python.exe -m pytest tests/ -v
```

Result:
```
31 passed, 4 warnings in 16.51s
EXIT=0
```

Log: `docs/native-test-results/proof-pytest.log`

Coverage includes: health, inject, unauthorized/authorized reset, AI outage, bridge disconnect, latency, architecture, export, live E2E fault matrix, engine unit faults.

## Live API proof (HOST_SIM)

After inject overtemp:
```json
{
  "state": 4,
  "temperature_c": 95.0,
  "fault_flags": 1,
  "safe_stop_latched": true,
  "execution_mode": "HOST_SIM"
}
```

## UI proof

Screenshot: `docs/screenshots/proof-unit-tests-safe-stop.png`  
Shows WS LIVE, HOST_SIM, TEMP 95.0°C, SAFE_STOP LATCHED.

Native QNX runtime: not verified (SDP missing).
