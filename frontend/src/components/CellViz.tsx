import type { Telemetry } from "../types";
import { FAULT_HEARTBEAT, FAULT_OVERTEMP, FAULT_VIBRATION, stateLabel } from "../types";

export function CellViz({ telemetry }: { telemetry: Telemetry | null }) {
  const running = telemetry && Number(telemetry.state) === 2;
  const faulted = telemetry && (telemetry.fault_flags !== 0 || telemetry.safe_stop_latched);
  const angle = running ? 18 : faulted ? -8 : 4;
  const glow = faulted ? "#e4572e" : running ? "#2ec4b6" : "#7f97a8";

  return (
    <div className="cell-stage" aria-label="Robotic manufacturing cell">
      <svg viewBox="0 0 640 280" role="img">
        <defs>
          <linearGradient id="arm" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#9eb6c4" />
            <stop offset="100%" stopColor="#4d6575" />
          </linearGradient>
          <filter id="soft">
            <feGaussianBlur stdDeviation="4" />
          </filter>
        </defs>

        <rect x="40" y="210" width="560" height="14" fill="#1a2834" />
        <rect x="60" y="224" width="520" height="6" fill="#243544" />

        {/* Workpiece */}
        <rect
          x="430"
          y="178"
          width="70"
          height="32"
          rx="2"
          fill={faulted ? "#5a2a22" : "#2a3d4c"}
          stroke={glow}
          strokeWidth="1.5"
        />
        <text x="465" y="198" textAnchor="middle" fill="#a9c0ce" fontSize="10" fontFamily="IBM Plex Mono">
          PART
        </text>

        {/* Base */}
        <rect x="160" y="168" width="90" height="42" fill="#1c2a36" stroke="#3d5566" />
        <circle cx="205" cy="168" r="18" fill="#243544" stroke={glow} strokeWidth="2" />

        {/* Arm links */}
        <g transform={`rotate(${angle} 205 168)`}>
          <rect x="205" y="150" width="120" height="16" rx="3" fill="url(#arm)" />
          <circle cx="325" cy="158" r="10" fill="#2a3d4c" stroke={glow} />
          <g transform={`rotate(${running ? 35 : faulted ? -20 : 12} 325 158)`}>
            <rect x="325" y="150" width="90" height="14" rx="3" fill="url(#arm)" />
            <polygon
              points="415,147 445,157 415,167"
              fill={faulted ? "#e4572e" : "#2ec4b6"}
              opacity="0.9"
            />
          </g>
        </g>

        {/* Sensor callouts */}
        <g fontFamily="IBM Plex Mono" fontSize="10" fill="#7f97a8">
          <circle cx="120" cy="70" r="4" fill={telemetry && telemetry.fault_flags & FAULT_OVERTEMP ? "#e4572e" : "#2ec4b6"} />
          <text x="130" y="74">TEMP {telemetry ? telemetry.temperature_c.toFixed(1) : "--"}°C</text>
          <circle cx="120" cy="95" r="4" fill={telemetry && telemetry.fault_flags & FAULT_VIBRATION ? "#e4572e" : "#2ec4b6"} />
          <text x="130" y="99">VIB {telemetry ? telemetry.vibration_rms.toFixed(2) : "--"} RMS</text>
          <circle cx="120" cy="120" r="4" fill={telemetry && telemetry.fault_flags & FAULT_HEARTBEAT ? "#e4572e" : "#2ec4b6"} />
          <text x="130" y="124">HB {telemetry ? telemetry.heartbeat_age_ms : "--"} ms</text>
        </g>

        <text x="40" y="36" fill="#d7e6ef" fontSize="14" fontFamily="Space Grotesk" fontWeight="600">
          {telemetry?.cell_name ?? "CELL-A1"} · {telemetry ? stateLabel(telemetry.state) : "OFFLINE"}
        </text>
        {faulted && (
          <text x="40" y="56" fill="#e4572e" fontSize="12" fontFamily="IBM Plex Mono">
            SAFE-STOP LATCHED
          </text>
        )}

        <circle cx="560" cy="48" r="22" fill={glow} opacity="0.15" filter="url(#soft)" />
        <circle cx="560" cy="48" r="8" fill={glow} />
      </svg>
    </div>
  );
}
