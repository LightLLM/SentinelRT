# QNX Implementation Evidence

## Native API usage (source)

| Capability | File | API / approach |
|------------|------|----------------|
| Named channel | `qnx/src/ipc.c` | `name_attach` / `name_open` |
| Channel id | `qnx/src/ipc.c` | `g_attach->chid` from attach |
| Message pass | `qnx/src/main.c`, `ipc.c` | `MsgReceive`, `MsgReply`, `MsgSend` |
| Timer pulses | `qnx/src/watchdog.c` | `timer_create(CLOCK_MONOTONIC)`, `SIGEV_PULSE_INIT` |
| Monotonic time | `qnx/src/time_util.c` | `CLOCK_MONOTONIC` |
| Fault FSM | `qnx/src/fault_detector.c` | Deterministic transitions |
| Safe-stop latch | `qnx/src/safe_stop.c` | Latched until authorized reset |
| Latency client | `qnx/src/client_bench.c` | Handshake + GET_TELEMETRY loop |

Build (when SDP 8.0 installed):

```bash
source ~/qnx800/qnxsdp-env.sh
cd qnx && make check-env && make qnx && make client
```

## Runtime status (2026-12-09)

- `qcc` / SDP: **not detected** — see `docs/native-test-results/environment.txt`
- Native binary execution: **NOT VERIFIED**
- Host simulator + API tests: **31 passed** (`host-pytest-rerun.log`)

All published host latency numbers are **HOST_SIM**, not native QNX IPC latency.
