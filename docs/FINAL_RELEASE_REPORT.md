# SentinelRT — Final Release Report

**Date:** 2026-12-14  
**Deadline:** 2026-12-15 11:00 AM Pacific  
**Repo:** https://github.com/LightLLM/SentinelRT  
**Devpost (existing):** https://devpost.com/software/sentinelrt-real-time-industrial-fault-recovery  
**Live demo:** https://sentinelrt.vercel.app  

## Executive verdict

**Engineering READY** for Devpost content update and video recording.  
**Not fully submitted** until owner completes YouTube upload, Devpost submit, and MIT approval.

| Gate | Result |
|------|--------|
| Host tests | **PASS** — 31/31 |
| Frontend build | **PASS** |
| Native QNX compile | **PASS** — SDP 8.0 `qcc` |
| Native QNX execute | **PASS** — QEMU QSTI (virtualized) |
| Public Vercel | **PASS** |
| License / YouTube / Devpost click | **OWNER APPROVAL REQUIRED** |

## Native evidence (high level)

- Target: `QNX qnxqemu 8.0.0 … x86_64` under QEMU 11.1  
- Handshake: `NATIVE_QNX protocol=1`  
- Faults: overtemp / vibration / heartbeat → latch; unauth reset denied; supervisor reset OK  
- Latency: MsgSend trials in `docs/native-test-results/latency-results.csv`  
- **Label:** virtualized QEMU — not physical WCET  

Full matrix: `docs/SUBMISSION_READINESS.md` · gaps: `docs/GAPS_AND_ROADMAP.md`

## Host tests

```
31 passed in ~10s
backend\.venv\Scripts\python.exe -m pytest tests/ -v
```

## Honesty rules

- Never present HOST_SIM timings as native QNX WCET  
- Never claim certified safety  
- Dashboard stays HOST_SIM until a live native handshake transport is configured  
