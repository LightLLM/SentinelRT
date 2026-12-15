# Video readiness checklist — 2026-12-14

## Automated (just re-run)

| Gate | Result |
|------|--------|
| Host pytest | **31 passed** (`proof-pytest.log`) |
| Native engine online | **PASS** — `sentinel_rt_qnx` RECEIVE |
| Native handshake | **PASS** — `NATIVE_QNX protocol=1` |
| Native fault matrix | **PASS** — overtemp/vib/HB + unauth deny + supervisor reset |
| Native latency | **PASS** — MsgSend trials on QEMU |
| Local dashboard | http://127.0.0.1:5173 → API :8080 **UP** |
| Vercel | https://sentinelrt.vercel.app **200** |

## What to show on camera

1. **HOST_SIM UI** — Mission Control RUNNING → inject overtemp → SAFE_STOP LATCHED  
2. Unauthorized reset denied → supervisor reset  
3. Terminal: QNX `uname -a` + `~/sentinel_rt_client fault` output  
4. Say: native is **QEMU virtualized QSTI**, not physical WCET / not certified safety  
5. Links: GitHub `LightLLM/SentinelRT` + Vercel

## Demo script

`docs/DEMO_SCRIPT_165s.md` (updated for native-available)

## Owner still needed after recording

- YouTube upload  
- Devpost submit click  
- MIT approval if required by contest rules  
