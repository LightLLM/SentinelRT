# Dependency Inventory (2026-12-09)

## Runtime — backend (`backend/requirements.txt`)

fastapi==0.115.6, uvicorn[standard]==0.34.0, pydantic==2.10.4, aiosqlite==0.20.0, httpx==0.28.1, websockets==14.1, python-multipart==0.0.20

## Dev — backend

pytest==8.3.4, pytest-asyncio==0.25.0

## Runtime — frontend (`frontend/package.json`)

react ^19, react-dom ^19, recharts ^2.15

## Dev — frontend

vite ^6, typescript ~5.7, @vitejs/plugin-react ^4, @types/react ^19

## Native

QNX SDP 8.0 toolchain (`qcc`) — **not installed on audit host**; not vendored.
