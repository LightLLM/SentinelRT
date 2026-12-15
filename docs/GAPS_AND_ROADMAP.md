# Gaps and improvement roadmap

Honest list of what works vs what still needs work. Updated 2026-12-14.

## Done (shipped / verified)

| Area | Status |
|------|--------|
| Host simulator + FastAPI + WebSocket UI | Verified — 31/31 pytest |
| SAFE_STOP latch, unauth reset deny, supervisor reset | Verified host + native |
| AI advisory only / outage fallback | Verified in tests |
| QNX SDP 8.0 install + `qcc` cross-compile | Verified |
| Native engine on QEMU QSTI | Verified — MsgSend latency + fault matrix |
| Public GitHub + Vercel demo | Verified healthy |
| Devpost content draft | `docs/DEVPOST_FINAL.md` |

## Gaps to close (priority order)

### P0 — Contest / submission (owner)

1. **YouTube demo upload** — record using `DEMO_SCRIPT_165s.md`  
2. **Devpost submit click** — update existing project; do not create a new one  
3. **MIT license grant** — remove “proposed” note in `LICENSE` after explicit OK  
4. **Seeknimbly compliance confirm** — no proprietary customer material in repo  

### P1 — Product / demo polish

5. **Dashboard ↔ native live bridge** — `SENTINEL_NATIVE_ENDPOINT` + transport so UI can show `NATIVE_QNX` while QEMU runs (today: native proven via SSH client; UI defaults HOST_SIM)  
6. **Fresh video screenshots in README** — keep `docs/screenshots/` current for judges  
7. **Silence aiosqlite TestClient shutdown warning** — cosmetic pytest warning only  
8. **Pin Python version for Vercel** — add `.python-version` (3.12) to avoid drift  

### P2 — Native depth

9. **Physical board / Raspberry Pi QSTI** — optional; currently QEMU-only (must stay labeled virtualized)  
10. **WSL apt qemu + official `mkqnximage --run` path** — Windows QEMU works; Ubuntu path still nicer for networking docs  
11. **Tutorial dry-run from clean clone** — walk `QNX_TUTORIAL.md` end-to-end on a fresh machine  
12. **Watchdog fault-injection log** — engine arms watchdog; dedicated pulse-starvation demo not yet scripted  

### P3 — Hardening

13. **Rotate demo tokens** — supervisor/operator tokens are demo constants  
14. **CI** — GitHub Actions for pytest + frontend build on every push  
15. **Chunk-split frontend bundle** — Vite warns >500 kB  

## What not to claim

- Physical hardware WCET  
- Certified / SIL / functional-safety compliance  
- That the Vercel dashboard is running the QNX binary in-cloud (it is HOST_SIM / API sim)  
