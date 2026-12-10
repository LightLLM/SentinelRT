# Final Demo Script (~2:50) — Do Not Upload Without Owner Approval

## Prep

- Terminal A: backend `:8080`
- Terminal B: frontend `:5173`
- Optional Terminal C: QNX serial/SSH (only if native verified)
- Chrome on dashboard
- Speak clearly; keep total under 3:00

## Script

**0:00–0:20 — Problem**  
Industrial cells need stop behavior that survives UI or AI failure. SentinelRT keeps the native latch authoritative.

**0:20–0:40 — Architecture**  
Show architecture panel: QNX engine → bridge → FastAPI → dashboard. Point at `HOST_SIM` or `NATIVE_QNX` badge — explain honesty of labeling.

**0:40–1:00 — Live telemetry**  
Healthy RUNNING cell, charts updating, WS live.

**1:00–1:25 — Fault**  
Inject Overtemp. Show SAFE-STOP LATCHED, incident timeline, recovery steps. Emphasize advisory ≠ control.

**1:25–1:45 — Guardrails**  
Unauthorized reset fails. Clear faults. Supervisor reset recovers to IDLE.

**1:45–2:05 — Resilience**  
Toggle AI outage → rule-based fallback; native/sim latch unchanged.

**2:05–2:25 — Evidence**  
Host latency labeled HOST_SIM. If native available, show QNX terminal + measured IPC stats; else state blocker honestly.

**2:25–2:50 — Close**  
GitHub: https://github.com/LightLLM/SentinelRT — reproducible README — demo only, not certified safety.

## Recording note

Do not splice fabricated terminal output. If native is unavailable, say so on camera.
