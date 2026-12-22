import { useEffect, useState } from "react";
import { api } from "../api";
import { CountBar, SeverityPie, TrendLine } from "../components/Charts.jsx";
import { CaseTable, Stat, pct } from "../components/ui.jsx";

const TABS = [["pending", "Pending review"], ["", "All cases"]];

export default function DoctorDashboard() {
  const [tab, setTab] = useState("pending");
  const [rows, setRows] = useState([]);
  const [stats, setStats] = useState(null);

  useEffect(() => { api.analytics().then(setStats); }, []);
  useEffect(() => { api.predictions(tab).then(setRows); }, [tab]);

  return (
    <div className="space-y-6">
      <div><p className="eyebrow">Clinical review</p><h1>Doctor dashboard</h1></div>

      {stats && (
        <div className="grid gap-4 sm:grid-cols-4">
          <Stat label="Total cases" value={stats.total} />
          <Stat label="Pending review" value={stats.pending} />
          <Stat label="Avg. AI confidence" value={stats.total ? pct(stats.avg_confidence) : "–"} />
          <Stat label="AI agreement rate" value={stats.approval_rate == null ? "–" : pct(stats.approval_rate)} hint="approved ÷ reviewed" />
        </div>
      )}

      {stats && stats.total > 0 && (
        <div className="grid gap-4 lg:grid-cols-3">
          <div className="card lg:col-span-2"><h2 className="mb-2 font-semibold">Cases by predicted disease</h2><CountBar data={stats.by_disease} /></div>
          <div className="card"><h2 className="mb-2 font-semibold">Severity split</h2><SeverityPie data={stats.by_severity} /></div>
          <div className="card lg:col-span-3"><h2 className="mb-2 font-semibold">Cases per day</h2><TrendLine data={stats.per_day} /></div>
        </div>
      )}

      <div className="card">
        <div className="mb-3 flex gap-2">
          {TABS.map(([k, label]) => (
            <button key={k} onClick={() => setTab(k)}
              className={`rounded-lg px-3 py-1.5 text-sm font-medium ${tab === k ? "bg-brand-600 text-white" : "bg-slate-100 text-slate-600"}`}>
              {label}
            </button>
          ))}
        </div>
        <CaseTable rows={rows} showPatient />
      </div>
    </div>
  );
}
