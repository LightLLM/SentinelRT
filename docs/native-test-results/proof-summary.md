# Native QNX proof — 2026-12-14T21:33:23.7424327-07:00

## Target
- OS: `QNX qnxqemu 8.0.0 ... x86pc x86_64` (QSTI under QEMU 11.1 — **virtualized**)
- Engine: `[SentinelRT] NATIVE_QNX engine online`
- Handshake: `handshake ok: NATIVE_QNX protocol=1`

## IPC latency (200 trials, MsgSend/MsgReceive)
From `latency-results.csv` / `native-client.log`:
`NATIVE_QNX IPC latency ns: n=200 min=1422 median=2919 p95=4228 p99=5343 max=6420 mean=2730`

## Fault matrix (native)
From `native-fault-tests.log`:
- overtemp / vibration / heartbeat → SAFE_STOP latch
- unauthorized reset → `reset_denied`
- supervisor reset → `reset_ok` latch cleared
- concurrent faults → latch + recover

## Cross-compile
- `qcc -Vgcc_ntox86_64` built ELF binaries under `qnx/out/`

Host pytest 31/31 and Vercel HOST_SIM remain separate verified paths.
