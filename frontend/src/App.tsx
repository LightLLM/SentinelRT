import { useEffect, useState } from "react";
import { api } from "./api";
import { CellViz } from "./components/CellViz";
import { TelemetryCharts } from "./components/TelemetryCharts";
import type { ArchitectureInfo } from "./types";
import { FAULT_HEARTBEAT, FAULT_OVERTEMP, FAULT_VIBRATION, stateLabel } from "./types";
import { useTelemetry } from "./useTelemetry";

function fmtNs(ns: number | null | undefined): string {
  if (ns == null) return "—";
  if (ns < 1_000) return `${ns.toFixed(0)} ns`;
  if (ns < 1_000_000) return `${(ns / 1_000).toFixed(1)} µs`;
  return `${(ns / 1_000_000).toFixed(2)} ms`;
}

export default function App() {
  const { telemetry, connected, history, incidents, latency, recovery, error, refreshSide } =
    useTelemetry();
  const [arch, setArch] = useState<ArchitectureInfo | null>(null);
  const [busy, setBusy] = useState(false);
  const [toast, setToast] = useState<string | null>(null);

  useEffect(() => {
    void api.architecture().then(setArch).catch(() => undefined);
  }, []);

  useEffect(() => {
    if (!telemetry) return;
    void api.architecture().then(setArch).catch(() => undefined);
  }, [telemetry?.ai_available, telemetry?.bridge_connected]);

  async function run(label: string, fn: () => Promise<unknown>) {
    setBusy(true);
    setToast(null);
    try {
      await fn();
      setToast(label);
      await refreshSide();
    } catch (e) {
      setToast(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  const t = telemetry;
  const mode = t?.execution_mode ?? "HOST_SIM";

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">QNX · Real-Time · Industrial</div>
          <h1>SentinelRT</h1>
          <p>
            Immediate fault detection and recovery for robotic cells. Native QNX
            response stays authoritative — the advisor never overrides it.
          </p>
        </div>
        <div className="status-rail">
          <span className={`pill ${connected ? "ok" : "danger"}`}>
            <span className="dot" /> WS {connected ? "live" : "reconnecting"}
          </span>
          <span className={`pill ${t?.bridge_connected ? "ok" : "warn"}`}>
            <span className="dot" /> QNX bridge {t?.bridge_connected ? "up" : "down"}
          </span>
          <span className={`pill ${t?.ai_available ? "ok" : "warn"}`}>
            <span className="dot" /> AI {t?.ai_available ? "online" : "fallback"}
          </span>
          <span
            className={`pill ${
              mode === "NATIVE_QNX" ? "ok" : mode === "DISCONNECTED" ? "danger" : ""
            }`}
          >
            <span className="dot" /> {mode}
          </span>
          {t?.telemetry_stale ? (
            <span className="pill warn">
              <span className="dot" /> Stale telemetry
            </span>
          ) : null}
        </div>
      </header>

      {error && <div className="error-banner">Backend: {error}</div>}
      {toast && <div className="error-banner" style={{ borderColor: "rgba(46,196,182,.35)", color: "#9fe8de" }}>{toast}</div>}

      <div className="layout">
        <div className="stack">
          <section className="panel">
            <h2>Manufacturing Cell</h2>
            <CellViz telemetry={t} />
            <div className="cell-meta">
              <div className={`metric ${t && t.fault_flags & FAULT_OVERTEMP ? "danger" : "ok"}`}>
                <label>Temperature</label>
                <strong>{t ? `${t.temperature_c.toFixed(1)}°C` : "—"}</strong>
              </div>
              <div className={`metric ${t && t.fault_flags & FAULT_VIBRATION ? "danger" : "ok"}`}>
                <label>Vibration</label>
                <strong>{t ? t.vibration_rms.toFixed(3) : "—"}</strong>
              </div>
              <div className={`metric ${t && t.fault_flags & FAULT_HEARTBEAT ? "danger" : "ok"}`}>
                <label>Heartbeat age</label>
                <strong>{t ? `${t.heartbeat_age_ms} ms` : "—"}</strong>
              </div>
              <div className={`metric ${t?.safe_stop_latched ? "danger" : "ok"}`}>
                <label>State</label>
                <strong>{t ? stateLabel(t.state) : "—"}</strong>
              </div>
            </div>
          </section>

          <section className="panel">
            <h2>Live Telemetry</h2>
            <TelemetryCharts history={history} />
          </section>

          <section className="panel">
            <h2>Fault Injection & Control</h2>
            <div className="btn-row">
              <button className="action ok" disabled={busy} onClick={() => run("Started", api.start)}>
                Start
              </button>
              <button className="action" disabled={busy} onClick={() => run("Stopped", api.stop)}>
                Stop
              </button>
              <button
                className="action danger"
                disabled={busy}
                onClick={() => run("Overtemp injected", () => api.inject("overtemp"))}
              >
                Overtemp
              </button>
              <button
                className="action danger"
                disabled={busy}
                onClick={() => run("Vibration injected", () => api.inject("vibration"))}
              >
                Vibration
              </button>
              <button
                className="action danger"
                disabled={busy}
                onClick={() => run("Heartbeat fault", () => api.inject("heartbeat"))}
              >
                Heartbeat loss
              </button>
              <button
                className="action danger"
                disabled={busy}
                onClick={() => run("Concurrent faults", () => api.inject("concurrent"))}
              >
                Concurrent
              </button>
              <button
                className="action"
                disabled={busy}
                onClick={() => run("Faults cleared", () => api.clear())}
              >
                Clear faults
              </button>
              <button
                className="action ok"
                disabled={busy}
                onClick={() => run("Supervisor reset", () => api.reset("sup-alice"))}
              >
                Supervisor reset
              </button>
              <button
                className="action"
                disabled={busy}
                onClick={() =>
                  run("Unauthorized reset attempted", async () => {
                    await api.command({
                      cmd: "reset",
                      operator_id: "op-demo",
                      supervisor_approved: false,
                    });
                  })
                }
              >
                Unauthorized reset
              </button>
              <button
                className="action"
                disabled={busy}
                onClick={() =>
                  run(
                    t?.ai_available ? "AI outage simulated" : "AI restored",
                    () => api.aiOutage(!t?.ai_available)
                  )
                }
              >
                Toggle AI outage
              </button>
              <button
                className="action"
                disabled={busy}
                onClick={() =>
                  run(
                    t?.bridge_connected ? "Bridge disconnected" : "Bridge restored",
                    () => api.bridge(!t?.bridge_connected)
                  )
                }
              >
                Toggle bridge
              </button>
              <a className="action" href={api.exportReportUrl()} target="_blank" rel="noreferrer">
                Export report
              </a>
            </div>
          </section>
        </div>

        <div className="stack">
          <section className="panel">
            <h2>Performance Analytics</h2>
            <div className="stats-grid">
              <div className="metric">
                <label>Samples ({latency?.source ?? mode})</label>
                <strong>{latency?.count ?? 0}</strong>
              </div>
              <div className="metric">
                <label>Median</label>
                <strong>{fmtNs(latency?.median_ns)}</strong>
              </div>
              <div className="metric">
                <label>p95</label>
                <strong>{fmtNs(latency?.p95_ns)}</strong>
              </div>
              <div className="metric">
                <label>p99 / max</label>
                <strong>
                  {fmtNs(latency?.p99_ns)} / {fmtNs(latency?.max_ns)}
                </strong>
              </div>
            </div>
            <p className="caution" style={{ marginTop: "0.85rem" }}>
              Latencies shown are measured on this host ({mode}). Native QNX
              IPC timings require SDP 8.0 + virtual target — not fabricated here.
            </p>
          </section>

          <section className="panel recovery">
            <h2>Recovery Recommendations</h2>
            {recovery ? (
              <>
                <ol>
                  {recovery.steps.map((s) => (
                    <li key={s}>{s}</li>
                  ))}
                </ol>
                <div className="caution">
                  {recovery.ai_generated ? "AI advisory" : "Rule-based fallback"} —{" "}
                  {recovery.caution}
                </div>
              </>
            ) : (
              <p style={{ color: "var(--muted)" }}>Waiting for advisor…</p>
            )}
          </section>

          <section className="panel">
            <h2>Incident Timeline</h2>
            <div className="timeline">
              {incidents.length === 0 && (
                <div style={{ color: "var(--muted)", fontSize: "0.85rem" }}>No incidents yet.</div>
              )}
              {incidents.map((i) => (
                <div className="timeline-item" key={i.id ?? `${i.ts_ns}-${i.event_type}`}>
                  <time>{new Date(i.ts_ns / 1e6).toLocaleTimeString()}</time>
                  <div>
                    <div className="etype">{i.event_type}</div>
                    <div>{i.detail || stateLabel(i.state)}</div>
                  </div>
                </div>
              ))}
            </div>
          </section>

          <section className="panel">
            <h2>System Architecture</h2>
            <div className="arch-list">
              {(arch?.layers ?? []).map((layer) => (
                <div className="arch-row" key={layer.name}>
                  <strong>{layer.name}</strong>
                  <span style={{ color: "var(--muted)" }}>{layer.role}</span>
                  <span className="status">{layer.status}</span>
                </div>
              ))}
            </div>
          </section>
        </div>
      </div>

      <footer className="footnote">
        SentinelRT v1.1 demonstration — not a certified industrial safety system. Mode badge shows
        HOST_SIM until a live native handshake. Native QNX proven on QEMU QSTI (see repo evidence).
        QNX Everywhere Hackathon · protocol v{arch?.protocol_version ?? 1} · seq {t?.seq ?? 0}
      </footer>
    </div>
  );
}
