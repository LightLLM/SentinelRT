# SentinelRT — Submission Readiness Matrix

**Generated:** 2026-12-09  
**Repo:** https://github.com/LightLLM/SentinelRT  
**Existing Devpost:** https://devpost.com/software/sentinelrt-real-time-industrial-fault-recovery  
**Competition deadline:** 2026-12-15 11:00 AM PT  
**Recommended category:** Robotics & Medical  

Statuses used exclusively: `VERIFIED` | `IMPLEMENTED BUT UNVERIFIED` | `FAILED` | `BLOCKED` | `OWNER APPROVAL REQUIRED` | `NOT APPLICABLE`

| Requirement | Current status | Evidence file | Actual test command | Actual result | Outstanding blocker | Required corrective action |
|-------------|---------------|---------------|---------------------|---------------|---------------------|----------------------------|
| Public GitHub repository | VERIFIED | https://github.com/LightLLM/SentinelRT | `gh repo view LightLLM/SentinelRT --json visibility,url` | PUBLIC | — | Keep public through judging |
| Host automated tests (31) | VERIFIED | `docs/native-test-results/host-pytest-rerun.log` | `backend\.venv\Scripts\python.exe -m pytest tests/ -v` | 31 passed (2026-12-09 rerun) | aiosqlite shutdown warning on one TestClient case | Optional harden; not a fail |
| Host fault matrix (overtemp/vib/hb/concurrent) | VERIFIED | `tests/test_engine.py`, `tests/test_e2e_live.py`, screenshots | same pytest + browser E2E | PASS on HOST_SIM | — | Keep labeled HOST_SIM |
| Unauthorized reset rejection | VERIFIED | `tests/`, `docs/screenshots/e2e-03-unauthorized-reset.png`, timeline `reset_denied` | pytest + UI click | PASS | — | — |
| Supervisor recovery | VERIFIED | `docs/screenshots/e2e-04-recovered.png` | UI clear + supervisor reset | PASS HOST_SIM | — | — |
| AI outage fallback | VERIFIED | `docs/screenshots/e2e-06-ai-outage.png` | Toggle AI outage | PASS | — | — |
| AI never overrides latch | VERIFIED | `backend/app/recovery.py`, engine safe-stop | unit + E2E | Advisory only | — | Maintain separation |
| Browser mission-control UI | VERIFIED | `docs/screenshots/e2e-01-running.png` … `e2e-06-*.png` | Chrome/browser MCP against :5173 | PASS HOST_SIM | Native screenshots N/A | Capture native shots after SDP |
| QNX SDP 8.0 installed | BLOCKED | `docs/native-test-results/environment.txt` | `where qcc`; WSL probe | qcc MISSING | myQNX license + install | Owner: `docs/QNX_INSTALL_OWNER_STEPS.md` |
| `qcc` / compiler version | BLOCKED | `docs/native-test-results/compiler-version.txt` | `qcc -V` | NOT AVAILABLE | SDP | Install SDP |
| Native `make qnx` build | BLOCKED | `docs/native-test-results/build.log` | `cd qnx && make qnx` | NOT RUN | No toolchain | Install SDP; rerun make |
| Native binary on QNX target | BLOCKED | `docs/native-test-results/execution.log` | deploy + run | NOT RUN | No target | QSTI QEMU on Ubuntu 22.04/24.04 |
| Native MsgSend/MsgReceive | IMPLEMENTED BUT UNVERIFIED | `qnx/src/ipc.c`, `qnx/src/main.c` | target IPC test | Source ready; runtime not run | SDP/target | Build + `sentinel_rt_client` |
| Timer pulses / watchdog | IMPLEMENTED BUT UNVERIFIED | `qnx/src/watchdog.c` | target watchdog log | NOT RUN | SDP/target | Arm timer; capture pulse log |
| Native fault injection | BLOCKED | `docs/native-test-results/fault-injection.log` | client inject cmds | NOT RUN | SDP/target | Run matrix on target |
| Native latency benchmarks | BLOCKED | `docs/native-test-results/latency-results.csv` | `sentinel_rt_client N` | No observations | SDP/target | Collect CSV; never use HOST_SIM as native |
| Dashboard NATIVE_QNX only after handshake | VERIFIED (policy) | `backend/app/native_bridge.py` | `POST /api/native/handshake` | Returns HOST_SIM/DISCONNECTED without live engine | Live target | Wire TCP/SSH proxy after target up |
| LICENSE grant | OWNER APPROVAL REQUIRED | `LICENSE` (proposed MIT) | GitHub license detect | File present; note says pending approval | Owner legal OK | Explicitly approve MIT |
| No secrets in repo | VERIFIED | `.gitignore`, scan of tree | `git ls-files` review | No .env secrets committed | — | Keep scanning |
| No proprietary Seeknimbly / SDP binaries | VERIFIED | repo tree | manual audit | Only project sources | — | Never commit SDP images |
| THIRD_PARTY_NOTICES | VERIFIED | `THIRD_PARTY_NOTICES.md` | file present after this push | Written | — | Update when deps change |
| SECURITY.md | VERIFIED | `SECURITY.md` | file present | Written | — | — |
| Reproducible host README | VERIFIED | `README.md` | clean follow of host steps | Host path works (prior runs) | Native path blocked | Update after SDP |
| Clean-clone judge test | IMPLEMENTED BUT UNVERIFIED | — | clone to temp dir + README | Not re-run this session as full clean clone | Time; venv already present | Optional: clone to `%TEMP%\SentinelRT-clean` |
| Demo script < 3 min | VERIFIED | `docs/DEMO_SCRIPT.md`, `docs/DEMO_SCRIPT_FINAL.md` | review | Script ready | Video not recorded | Owner approves YouTube upload |
| Bonus tutorial | IMPLEMENTED BUT UNVERIFIED | `docs/QNX_TUTORIAL.md` | tutorial build steps | Expanded; cannot execute without SDP | SDP | Test tutorial end-to-end on QEMU |
| Devpost content package | VERIFIED | `docs/DEVPOST_FINAL.md` | review | Draft for **existing** project | Owner submits | Do not create new Devpost |
| Devpost final submit | OWNER APPROVAL REQUIRED | Devpost UI | — | Not submitted by agent | Owner declarations | Owner submits before deadline |
| YouTube demo upload | OWNER APPROVAL REQUIRED | — | — | Not uploaded | Owner | Record + upload after native if possible |
| Vercel public demo | NOT APPLICABLE / optional | `vercel.json` | — | Deferred until native + API hosting | Cost/backend host | Optional later; $0 constraint |
| QEMU results labeled virtualized | NOT APPLICABLE yet | policy in docs | — | Will label when collected | No QEMU yet | Never claim physical HW |
| Certified safety claims avoided | VERIFIED | README, UI footer, LICENSE note | review | Explicit demo disclaimer | — | Keep forever |

## Submission readiness verdict

**NOT READY for final Devpost submission** while native QNX validation remains BLOCKED and owner approvals remain open.

Host simulation path is strong and independently re-verified (31/31). Native evidence must be captured after SDP install before claiming NATIVE_QNX.
