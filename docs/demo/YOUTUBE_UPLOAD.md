# YouTube upload — SentinelRT demo

**Video file (ready now):**  
`D:\QNXHackathon\SentinelRT\docs\demo\SentinelRT_Demo_YouTube.mp4`  
(~2:27, 1080p, captions on-screen + TTS narration)

**Voiceover text:** `VOICEOVER_SCRIPT.txt` (same folder)

## Suggested YouTube metadata

**Title**
```
SentinelRT — Real-Time Industrial Fault Recovery on QNX (Everywhere Hackathon)
```

**Description**
```
SentinelRT detects cell faults and latches a simulated SAFE-STOP using QNX Neutrino-style message passing. The AI advisor recommends; it never overrides the latch.

Demo highlights:
• Live Mission Control (HOST_SIM dashboard)
• Overtemp → SAFE_STOP LATCHED
• Unauthorized reset denied; supervisor reset recovers
• Native QNX 8.0 proof on QEMU QSTI (virtualized — not physical WCET)
• Host automated tests: 31/31 passed

Links:
• GitHub: https://github.com/LightLLM/SentinelRT
• Live demo: https://sentinelrt.vercel.app
• Devpost: https://devpost.com/software/sentinelrt-real-time-industrial-fault-recovery

Built for the QNX Everywhere Hackathon.
Demonstration only — not a certified industrial safety system.
```

**Tags**  
`QNX`, `QNX Everywhere`, `hackathon`, `real-time`, `industrial`, `fault detection`, `SentinelRT`, `QEMU`

**Visibility:** Unlisted or Public (Devpost needs a public or unlisted URL judges can open)

## Upload steps (2 minutes)

1. Open https://studio.youtube.com → **Create** → **Upload videos**
2. Select `SentinelRT_Demo_YouTube.mp4`
3. Paste title + description above
4. Thumbnail: use `docs/screenshots/video-02-safe-stop.png`
5. Publish / Save → copy the video URL into Devpost **Demo video** field
6. Submit the existing Devpost project (do not create a new one)

## Optional: re-record live with your voice

1. Open http://127.0.0.1:5173 and a terminal SSH `qnxuser@127.0.0.1 -p 2222`
2. Follow `docs/DEMO_SCRIPT_165s.md`
3. Screen-record with Xbox Game Bar (`Win+G`) or OBS
