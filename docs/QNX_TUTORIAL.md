# Building a Deterministic Industrial Watchdog with QNX 8.0

**Native IPC, Timer Pulses, and Fault Recovery**  
Tutorial URL for Devpost Best Codelab field:  
https://github.com/LightLLM/SentinelRT/blob/main/docs/QNX_TUTORIAL.md

> Status: Instructions drafted against official QNX Everywhere docs.  
> **End-to-end execution on this workstation is BLOCKED until SDP 8.0 is installed.**  
> Expected output samples below are illustrative until replaced with measured logs in `docs/native-test-results/`.

## Learning objectives

1. Obtain QNX Everywhere SDP 8.0 and a QEMU Quick Start target.
2. Implement a named channel server using QNX message passing.
3. Arm a `CLOCK_MONOTONIC` timer that delivers pulses.
4. Latch a simulated safe-stop and gate reset on authorization.
5. Measure IPC round-trip latency on the target (virtualized if QEMU).

## Prerequisites

- myQNX account + non-commercial license ([get started](https://qnx.software/en/developers/get-started/qnx-everywhere))
- QNX Software Center + SDP 8.0
- For QSTI QEMU: **Ubuntu 22.04 or 24.04** ([QSTI guide](https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.target_images/topic/qsti_qemu/about.html))
- This repository cloned

## 1. QNX Everywhere installation

Follow owner steps in `docs/QNX_INSTALL_OWNER_STEPS.md` (license acceptance requires the account owner).

## 2. QEMU target setup (official)

1. Install QEMU packages on Ubuntu 22.04/24.04 per QSTI docs.
2. In QSC, install `com.qnx.qnx800.quickstart.qemu`.
3. Unpack with the package’s `unpack_qemu_image.sh`.
4. `source ~/qnx800/qnxsdp-env.sh`
5. `mkqnximage --run`

Label all timings from this environment as **QEMU / virtualized**, not physical hardware.

## 3. Project sources

| Topic | File |
|-------|------|
| Protocol / faults | `qnx/include/sentinel_rt.h` |
| Named channel + MsgSend | `qnx/src/ipc.c` |
| Timer pulse watchdog | `qnx/src/watchdog.c` |
| Server loop | `qnx/src/main.c` |
| Safe-stop latch | `qnx/src/safe_stop.c` |
| Latency client | `qnx/src/client_bench.c` |

## 4. Native IPC walkthrough

1. Server: `name_attach(NULL, "sentinelrt.engine", 0)` → `chid`
2. Client: `name_open("sentinelrt.engine", 0)` → `coid`
3. Client `MsgSend(coid, &cmd, …, &reply, …)`
4. Server `MsgReceive` → handle → `MsgReply`

## 5. Timer pulse walkthrough

1. `ConnectAttach` to server channel for pulse delivery
2. `SIGEV_PULSE_INIT` with `SRT_PULSE_CODE_WATCH`
3. `timer_create(CLOCK_MONOTONIC, …)` + `timer_settime` period 50 ms
4. On `rcvid == 0`, treat as pulse and tick telemetry / fault eval

## 6. Fault latching

Threshold breach → set fault bits → `safe_stop_latched = true`.  
Reset requires cleared faults **and** supervisor token (`SRT_SUPERVISOR_TOKEN`).

## 7. Native compilation

```bash
source ~/qnx800/qnxsdp-env.sh
cd qnx
make check-env
make qnx
make client
```

Copy `out/sentinel_rt_qnx` and `out/sentinel_rt_client` to the target.

## 8. Execution

```bash
# on QNX target
./sentinel_rt_qnx &
./sentinel_rt_client 200 > /tmp/latency.csv
```

Capture stdout/stderr into `docs/native-test-results/`.

## 9. Benchmarking

`sentinel_rt_client` prints per-trial `latency_ns` and a stderr summary (min/median/p95/p99/max/mean).  
Do **not** claim hard real-time guarantees from observed maxima. QEMU ≠ physical WCET.

## 10. Troubleshooting

| Symptom | Check |
|---------|-------|
| `qcc` not found | Source `qnxsdp-env.sh` / use QNX command prompt |
| `name_open` fails | Server not running / name mismatch |
| No pulses | `timer_create` errno; ConnectAttach to correct chid |
| Dashboard still HOST_SIM | Expected until live handshake succeeds |

## 11. Expected vs measured output

**Expected (illustrative only):**

```text
[SentinelRT] NATIVE_QNX engine online name=sentinelrt.engine chid=…
handshake ok: NATIVE_QNX protocol=1
NATIVE_QNX IPC latency ns: n=200 min=… median=… p95=… p99=… max=…
```

**Measured on this repo’s CI/host as of 2026-12-09:** not available — see `docs/native-test-results/validation-summary.md`.

## Exercises

1. Add a fourth fault flag and update thresholds.
2. Log pulse jitter using consecutive `CLOCK_MONOTONIC` samples.
3. Bridge `GET_TELEMETRY` replies to the FastAPI native handshake path.

## Disclaimer

Educational sample only — not a certified safety system.
