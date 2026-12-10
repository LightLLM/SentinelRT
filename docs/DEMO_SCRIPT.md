# SentinelRT Demo Script (< 3 minutes)

1. **0:00–0:20 — Hook**  
   Open the dashboard. Show live cell viz, temperature/vibration/heartbeat charts, `HOST_SIM` or `NATIVE_QNX` badge.

2. **0:20–0:45 — Healthy operation**  
   Click **Start**. Point out QNX bridge WS live, running state, stable metrics.

3. **0:45–1:20 — Fault + latch**  
   Inject **Overtemp**. Show immediate SAFE-STOP latch, incident timeline entry, recovery steps. Emphasize: advisor is advisory; native path already stopped the cell.

4. **1:20–1:50 — Guardrails**  
   Try **Unauthorized reset** (fails). Clear faults, then **Supervisor reset**. Cell returns to IDLE.

5. **1:50–2:20 — Resilience**  
   Toggle **AI outage** — rule-based fallback still works. Toggle **bridge disconnect** — explain native engine continues independently (sim mirrors this policy).

6. **2:20–2:50 — Evidence**  
   Show latency panel (labeled HOST_SIM), architecture panel, export incident report. Mention QNX C sources under `qnx/` ready for SDP.

7. **2:50–3:00 — Close**  
   “SentinelRT: real-time detection on QNX, operator clarity on the dashboard — without letting AI override the safety path.”
