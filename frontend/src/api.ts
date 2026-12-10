import type {
  ArchitectureInfo,
  Incident,
  LatencyStats,
  RecoveryRecommendation,
  Telemetry,
} from "./types";

const API = import.meta.env.VITE_API_URL ?? "";

async function json<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json", ...(init?.headers || {}) },
    ...init,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  return res.json() as Promise<T>;
}

export const api = {
  health: () => json<{ ok: boolean; execution_mode: string }>("/api/health"),
  telemetry: () => json<Telemetry>("/api/telemetry"),
  command: (body: Record<string, unknown>) =>
    json("/api/command", { method: "POST", body: JSON.stringify(body) }),
  inject: (kind: string, operator_id = "op-demo") =>
    json(`/api/faults/inject/${kind}?operator_id=${operator_id}`, { method: "POST" }),
  clear: (fault_mask = 0xff, operator_id = "op-demo") =>
    json(`/api/faults/clear?fault_mask=${fault_mask}&operator_id=${operator_id}`, {
      method: "POST",
    }),
  reset: (operator_id = "sup-alice") =>
    json("/api/command", {
      method: "POST",
      body: JSON.stringify({
        cmd: "reset",
        operator_id,
        supervisor_approved: true,
      }),
    }),
  start: () =>
    json("/api/command", {
      method: "POST",
      body: JSON.stringify({ cmd: "start", operator_id: "op-demo" }),
    }),
  stop: () =>
    json("/api/command", {
      method: "POST",
      body: JSON.stringify({ cmd: "stop", operator_id: "op-demo" }),
    }),
  incidents: () => json<Incident[]>("/api/incidents"),
  latency: () => json<LatencyStats>("/api/analytics/latency"),
  recovery: () => json<RecoveryRecommendation>("/api/recovery"),
  architecture: () => json<ArchitectureInfo>("/api/architecture"),
  aiOutage: (available: boolean) =>
    json(`/api/demo/ai-outage?available=${available}`, { method: "POST" }),
  bridge: (connected: boolean) =>
    json(`/api/demo/bridge-disconnect?connected=${connected}`, { method: "POST" }),
  exportReportUrl: () => `${API}/api/incidents/export/report`,
};

export function wsUrl(): string {
  if (import.meta.env.VITE_WS_URL) return import.meta.env.VITE_WS_URL as string;
  if (import.meta.env.VITE_API_URL) {
    const u = new URL(import.meta.env.VITE_API_URL as string);
    return `${u.protocol === "https:" ? "wss:" : "ws:"}//${u.host}/ws/telemetry`;
  }
  // Prefer direct backend WS in local Vite to avoid proxy abort races.
  if (location.hostname === "127.0.0.1" || location.hostname === "localhost") {
    return "ws://127.0.0.1:8080/ws/telemetry";
  }
  const proto = location.protocol === "https:" ? "wss:" : "ws:";
  return `${proto}//${location.host}/ws/telemetry`;
}
