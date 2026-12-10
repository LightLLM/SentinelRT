# Bonus Tutorial Draft: QNX Message-Passing Watchdog for Fault Detection

## Goal

Build a minimal QNX 8.0 process that receives timer pulses and command messages, measures reply latency with `CLOCK_MONOTONIC`, and latches a fault flag.

## Prerequisites

- QNX SDP 8.0
- QEMU or hardware target from [QNX Everywhere](https://qnx.software/en/developers/get-started/qnx-everywhere)
- Official docs: https://www.qnx.com/developers/docs/8.0/

## Steps

1. Create a channel with `ChannelCreate(0)`.
2. Arm a `CLOCK_MONOTONIC` timer that delivers pulses (`SIGEV_PULSE_INIT`) every 50 ms.
3. Loop on `MsgReceive`:
   - `rcvid == 0` → pulse / watchdog tick; update heartbeat age; evaluate thresholds.
   - `rcvid > 0` → parse command; `MsgReply` with latency and state.
4. On threshold breach, set fault bits and latch safe-stop.
5. Accept reset only when faults are clear and an authorization token is present.

Reference implementation: `qnx/src/` in this repository.

## Verify

- Inject overtemperature and confirm latched safe-stop without dashboard connectivity.
- Disconnect the bridge process; confirm the native loop continues.
- Record pulse-to-handler latency on the target (label results `NATIVE_QNX`).

## Disclaimer

Educational sample only — not a certified safety system.
