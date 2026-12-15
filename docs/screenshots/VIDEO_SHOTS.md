# Video screenshots (v1.1)

| File | What it shows |
|------|----------------|
| `video-01-running.png` | WS LIVE, HOST_SIM, CELL RUNNING |
| `video-02-safe-stop.png` | Overtemp 95°C, SAFE_STOP LATCHED, architecture `verified_qemu_qsti` |
| `video-03-unauthorized-reset.png` | Banner: supervisor approval required; timeline `reset_denied` |
| `video-04-recovered-running.png` | After clear + supervisor reset + start |

Local UI for recording: http://127.0.0.1:5173  
Native terminal: `ssh -p 2222 qnxuser@127.0.0.1` → `~/sentinel_rt_client fault`
