import {
  Bar, BarChart, CartesianGrid, Cell, Line, LineChart, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis, Legend,
} from "recharts";

const COLORS = ["#46e3c2", "#83ed9e", "#f59e0b", "#ff8291", "#bc9cff", "#61cbff", "#f78fc6", "#c1db68"];

/** Horizontal bars of class probabilities. data = {name: prob} */
export function ProbabilityChart({ data, highlight }) {
  const rows = Object.entries(data).map(([name, p]) => ({ name, p: +(p * 100).toFixed(1) })).sort((a, b) => b.p - a.p);
  return (
    <ResponsiveContainer width="100%" height={rows.length * 34 + 20}>
      <BarChart data={rows} layout="vertical" margin={{ left: 20, right: 20 }}>
        <XAxis type="number" domain={[0, 100]} unit="%" fontSize={11} />
        <YAxis type="category" dataKey="name" width={150} fontSize={12} />
        <Tooltip contentStyle={{ background: "#102b35", border: "1px solid #42717a", borderRadius: 12 }} itemStyle={{ color: "#ddfff8" }} cursor={{ fill: "#ffffff08" }} formatter={(v) => `${v}%`} />
        <Bar dataKey="p" radius={[0, 4, 4, 0]}>
          {rows.map((r) => <Cell key={r.name} fill={r.name === highlight ? "#46e3c2" : "#518592"} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

/** SHAP feature-importance bars. Green = pushes toward the predicted disease, red = pushes away. */
export function ShapChart({ rows }) {
  const data = rows.map((r) => ({ name: r.label, v: +r.shap.toFixed(4) }));
  return (
    <ResponsiveContainer width="100%" height={data.length * 32 + 30}>
      <BarChart data={data} layout="vertical" margin={{ left: 30, right: 20 }}>
        <CartesianGrid horizontal={false} strokeDasharray="3 3" />
        <XAxis type="number" fontSize={11} />
        <YAxis type="category" dataKey="name" width={170} fontSize={12} />
        <Tooltip contentStyle={{ background: "#102b35", border: "1px solid #42717a", borderRadius: 12 }} itemStyle={{ color: "#ddfff8" }} cursor={{ fill: "#ffffff08" }} formatter={(v) => (v > 0 ? "+" : "") + v} />
        <Bar dataKey="v">
          {data.map((d, i) => <Cell key={i} fill={d.v >= 0 ? "#83ed9e" : "#ff8291"} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

export function CountBar({ data, height = 240 }) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <BarChart data={data}>
        <CartesianGrid vertical={false} strokeDasharray="3 3" />
        <XAxis dataKey="name" fontSize={11} interval={0} angle={-20} textAnchor="end" height={60} />
        <YAxis allowDecimals={false} fontSize={11} />
        <Tooltip contentStyle={{ background: "#102b35", border: "1px solid #42717a", borderRadius: 12 }} itemStyle={{ color: "#ddfff8" }} cursor={{ fill: "#ffffff08" }} />
        <Bar dataKey="count" radius={[4, 4, 0, 0]} isAnimationActive={false}>
          {data.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

export function SeverityPie({ data }) {
  const sevColor = { Mild: "#83ed9e", Moderate: "#f59e0b", Severe: "#ff8291" };
  const nonzero = data.filter((d) => d.count > 0);
  if (!nonzero.length) return <p className="py-10 text-center text-sm text-slate-400">No data yet.</p>;
  return (
    <ResponsiveContainer width="100%" height={240}>
      <PieChart>
        <Pie data={nonzero} dataKey="count" nameKey="name" outerRadius={85} label>
          {nonzero.map((d) => <Cell key={d.name} fill={sevColor[d.name]} />)}
        </Pie>
        <Legend />
        <Tooltip contentStyle={{ background: "#102b35", border: "1px solid #42717a", borderRadius: 12 }} itemStyle={{ color: "#ddfff8" }} cursor={{ fill: "#ffffff08" }} />
      </PieChart>
    </ResponsiveContainer>
  );
}

export function TrendLine({ data }) {
  if (!data.length) return <p className="py-10 text-center text-sm text-slate-400">No data yet.</p>;
  return (
    <ResponsiveContainer width="100%" height={240}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="date" fontSize={11} />
        <YAxis allowDecimals={false} fontSize={11} />
        <Tooltip contentStyle={{ background: "#102b35", border: "1px solid #42717a", borderRadius: 12 }} itemStyle={{ color: "#ddfff8" }} cursor={{ fill: "#ffffff08" }} />
        <Line type="monotone" dataKey="count" stroke="#46e3c2" strokeWidth={2} dot />
      </LineChart>
    </ResponsiveContainer>
  );
}
