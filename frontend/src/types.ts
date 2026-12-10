export type MachineState =
  | "BOOT"
  | "IDLE"
  | "RUNNING"
  | "FAULT"
  | "SAFE_STOP"
  | "RECOVERING"
  | number;

export interface Telemetry {
  seq: number;
  mono_ns: number;
  temperature_c: number;
  vibration_rms: number;
  heartbeat_age_ms: number;
  fault_flags: number;
  state: MachineState;
  safe_stop_latched: boolean;
  cell_name: string;
  execution_mode: string;
  latency_ns: number | null;
  bridge_connected: boolean;
  ai_available: boolean;
  telemetry_stale?: boolean;
  native_handshake_detail?: string;
}

export interface Incident {
  id?: number;
  ts_ns: number;
  event_type: string;
  fault_flags: number;
  state: MachineState;
  temperature_c: number;
  vibration_rms: number;
  heartbeat_age_ms: number;
  latency_ns?: number | null;
  detail: string;
  operator_id?: string | null;
}

export interface LatencyStats {
  count: number;
  median_ns: number;
  p95_ns: number;
  p99_ns: number;
  max_ns: number;
  source: string;
}

export interface RecoveryRecommendation {
  fault_flags: number;
  steps: string[];
  requires_supervisor: boolean;
  ai_generated: boolean;
  fallback_rule_based: boolean;
  caution: string;
}

export interface ArchitectureInfo {
  protocol_version: number;
  layers: { name: string; role: string; status: string }[];
  execution_mode: string;
  qnx_sdp_available: boolean;
  notes: string[];
}

export const STATE_NAMES: Record<number, string> = {
  0: "BOOT",
  1: "IDLE",
  2: "RUNNING",
  3: "FAULT",
  4: "SAFE_STOP",
  5: "RECOVERING",
};

export function stateLabel(state: MachineState): string {
  if (typeof state === "number") return STATE_NAMES[state] ?? String(state);
  return String(state);
}

export const FAULT_OVERTEMP = 1 << 0;
export const FAULT_VIBRATION = 1 << 1;
export const FAULT_HEARTBEAT = 1 << 2;
