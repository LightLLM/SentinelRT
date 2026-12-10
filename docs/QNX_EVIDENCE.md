# QNX Implementation Evidence

## Native API usage (source)

| Capability | File | API / approach |
|------------|------|----------------|
| Channel create | `qnx/src/ipc.c` | `ChannelCreate` |
| Connection attach | `qnx/src/ipc.c` | `ConnectAttach` |
| Message pass | `qnx/src/main.c` | `MsgReceive`, `MsgReply` |
| Timer pulses | `qnx/src/watchdog.c` | `timer_create`, `SIGEV_PULSE_INIT` |
| Monotonic time | `qnx/src/time_util.c` | `CLOCK_MONOTONIC` |
| Fault FSM | `qnx/src/fault_detector.c` | Deterministic transitions |
| Safe-stop latch | `qnx/src/safe_stop.c` | Latched until authorized reset |

Build for QNX target (when SDP 8.0 is installed):

```bash
# Source QNX SDP environment, then:
cd qnx && make qnx
# Deploy out/sentinel_rt_qnx to QEMU / hardware target
```

## Current host status (2026-12-09)

- `qcc` / QNX SDP 8.0: **not detected** on build host PATH
- Native binary execution: **not verified**
- Host simulator + API tests: **implemented and runnable**

All published latency numbers from this host are **HOST_SIM** measurements, not native QNX IPC latency.
