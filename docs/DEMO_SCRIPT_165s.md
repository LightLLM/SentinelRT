# Demo Script — 165 seconds (~2:45)

Do not upload to YouTube without owner approval.

| Time | Action |
|------|--------|
| 0:00–0:15 | Problem: cells need stop behavior when UI/AI fail |
| 0:15–0:35 | Architecture panel; **HOST_SIM** vs **NATIVE_QNX** honesty |
| 0:35–0:55 | Live RUNNING telemetry + charts |
| 0:55–1:15 | Inject overtemp → SAFE-STOP LATCHED |
| 1:15–1:30 | Unauthorized reset denied |
| 1:30–1:45 | Clear + supervisor reset → IDLE |
| 1:45–2:00 | AI outage → rule fallback; latch unchanged |
| 2:00–2:20 | Evidence: host tests 31 passed; native blocked **or** show real QNX logs if available |
| 2:20–2:45 | GitHub URL + disclaimer: simulation, not certified safety |

If native QNX is still unavailable on camera, say so explicitly — do not fake terminals.
