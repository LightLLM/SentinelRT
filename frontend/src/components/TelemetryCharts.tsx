import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { HistoryPoint } from "../useTelemetry";

export function TelemetryCharts({ history }: { history: HistoryPoint[] }) {
  const data = history.map((h, i) => ({
    i,
    temp: Number(h.temp.toFixed(2)),
    vib: Number(h.vib.toFixed(3)),
    hb: h.hb,
  }));

  return (
    <div className="chart-wrap">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data}>
          <CartesianGrid stroke="rgba(120,170,200,0.12)" />
          <XAxis dataKey="i" hide />
          <YAxis
            yAxisId="left"
            stroke="#7f97a8"
            tick={{ fill: "#7f97a8", fontSize: 10 }}
            width={36}
          />
          <YAxis
            yAxisId="right"
            orientation="right"
            stroke="#7f97a8"
            tick={{ fill: "#7f97a8", fontSize: 10 }}
            width={36}
          />
          <Tooltip
            contentStyle={{
              background: "#101820",
              border: "1px solid rgba(120,170,200,0.25)",
              fontFamily: "IBM Plex Mono",
              fontSize: 11,
            }}
          />
          <Legend wrapperStyle={{ fontSize: 11, fontFamily: "IBM Plex Mono" }} />
          <Line
            yAxisId="left"
            type="monotone"
            dataKey="temp"
            name="Temp °C"
            stroke="#2ec4b6"
            dot={false}
            strokeWidth={2}
            isAnimationActive={false}
          />
          <Line
            yAxisId="left"
            type="monotone"
            dataKey="vib"
            name="Vibration"
            stroke="#e8a838"
            dot={false}
            strokeWidth={2}
            isAnimationActive={false}
          />
          <Line
            yAxisId="right"
            type="monotone"
            dataKey="hb"
            name="HB age ms"
            stroke="#e4572e"
            dot={false}
            strokeWidth={1.5}
            isAnimationActive={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
