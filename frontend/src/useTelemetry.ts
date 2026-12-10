import { useCallback, useEffect, useRef, useState } from "react";
import { api, wsUrl } from "./api";
import type { Incident, LatencyStats, RecoveryRecommendation, Telemetry } from "./types";

export interface HistoryPoint {
  t: number;
  temp: number;
  vib: number;
  hb: number;
}

export function useTelemetry() {
  const [telemetry, setTelemetry] = useState<Telemetry | null>(null);
  const [connected, setConnected] = useState(false);
  const [history, setHistory] = useState<HistoryPoint[]>([]);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [latency, setLatency] = useState<LatencyStats | null>(null);
  const [recovery, setRecovery] = useState<RecoveryRecommendation | null>(null);
  const [error, setError] = useState<string | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const retryRef = useRef(0);

  const refreshSide = useCallback(async () => {
    try {
      const [inc, lat, rec] = await Promise.all([
        api.incidents(),
        api.latency(),
        api.recovery(),
      ]);
      setIncidents(inc);
      setLatency(lat);
      setRecovery(rec);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }, []);

  useEffect(() => {
    let cancelled = false;
    let timer: number | undefined;

    const connect = () => {
      const ws = new WebSocket(wsUrl());
      wsRef.current = ws;
      ws.onopen = () => {
        if (cancelled) return;
        setConnected(true);
        setError(null);
        retryRef.current = 0;
        void refreshSide();
      };
      ws.onmessage = (ev) => {
        try {
          const msg = JSON.parse(ev.data as string);
          if (msg.type === "telemetry" && msg.data) {
            const data = msg.data as Telemetry;
            setTelemetry(data);
            setHistory((h) => {
              const next = [
                ...h,
                {
                  t: Date.now(),
                  temp: data.temperature_c,
                  vib: data.vibration_rms,
                  hb: data.heartbeat_age_ms,
                },
              ];
              return next.slice(-90);
            });
          }
          if (msg.type === "command_result") void refreshSide();
          if (msg.type === "replay" && Array.isArray(msg.data)) {
            setIncidents(msg.data as Incident[]);
          }
        } catch {
          /* ignore malformed */
        }
      };
      ws.onclose = () => {
        setConnected(false);
        if (cancelled) return;
        const delay = Math.min(8000, 500 * 2 ** retryRef.current);
        retryRef.current += 1;
        timer = window.setTimeout(connect, delay);
      };
      ws.onerror = () => ws.close();
    };

    connect();
    const poll = window.setInterval(() => void refreshSide(), 4000);
    return () => {
      cancelled = true;
      window.clearInterval(poll);
      if (timer) window.clearTimeout(timer);
      wsRef.current?.close();
    };
  }, [refreshSide]);

  return {
    telemetry,
    connected,
    history,
    incidents,
    latency,
    recovery,
    error,
    refreshSide,
  };
}
