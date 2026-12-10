# Security Policy

## Product disclaimer

SentinelRT is a **hackathon demonstration**. It is **not** a certified industrial safety system, SIL-rated controller, or production safety PLC substitute.

## Reporting issues

Open a GitHub issue on https://github.com/LightLLM/SentinelRT for non-sensitive defects.  
Do not file credentials, private keys, or customer data in issues.

## Hardening expectations (demo)

- Demo supervisor token (`0xA11CED00`) is for local demonstration only — replace before any shared deployment.
- Do not expose the native QNX engine control channel directly to the public internet.
- Prefer read-only public demos; keep fault injection behind local/auth controls.
- Never commit `.env`, API tokens, myQNX passwords, or SDP license keys.

## Supported versions

Only the `main` branch of this repository is maintained for the hackathon window.
