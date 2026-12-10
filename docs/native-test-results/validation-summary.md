# Native Validation Summary

**Status:** BLOCKED (SDP 8.0 unavailable)  
**Date:** 2026-12-09  
**Host tests independently re-run:** 31 passed (see `host-pytest-rerun.log`)

| Check | Result |
|-------|--------|
| QNX SDP 8.0 installed | NO |
| `qcc` available | NO |
| Cross-compile `make qnx` | NOT ATTEMPTED (toolchain missing) |
| Binary on QNX target | NO |
| Native MsgReceive / MsgReply | Source present; runtime UNVERIFIED |
| Timer pulses | Source present; runtime UNVERIFIED |
| Native fault latch | Source present; runtime UNVERIFIED |
| Native latency CSV | NOT PRODUCED (would be fabricated) |
| Execution mode NATIVE_QNX in dashboard | Requires live handshake — not claimed |

## What was improved without SDP

- Hardened native C sources and Makefile for real SDP usage once available
- Explicit HOST_SIM / NATIVE_QNX / DISCONNECTED mode policy in bridge
- Submission readiness matrix and owner-approval gates documented

## Owner blockers

1. myQNX account + QNX Everywhere non-commercial license acceptance
2. Install QNX Software Center + SDP 8.0
3. Install/run QSTI for QEMU on Ubuntu 22.04 or 24.04 (or supported hardware target)
