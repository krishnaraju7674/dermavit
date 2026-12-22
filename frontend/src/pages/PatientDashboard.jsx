import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth.jsx";
import { CountBar, SeverityPie, TrendLine } from "../components/Charts.jsx";
import { CaseTable, Stat, pct } from "../components/ui.jsx";

export default function PatientDashboard() {
  const { user } = useAuth();
  const [rows, setRows] = useState([]);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    api.predictions().then(setRows);
    api.analytics().then(setStats);
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="eyebrow">Patient dashboard</p>
          <h1 className="text-2xl font-bold">Welcome, {user.name.split(" ")[0]}</h1>
          <p className="text-sm text-slate-500">Upload a skin-lesion photo with your symptoms to get an explainable AI assessment.</p>
        </div>
        <Link to="/patient/new" className="btn">+ New assessment</Link>
      </div>

      <div className="card flex flex-wrap items-center justify-between gap-3 border-brand-100 bg-brand-50">
        <div>
          <h2 className="font-semibold text-brand-700">Explore a sample assessment</h2>
          <p className="text-sm text-slate-600">Choose a sample image with symptoms to see how the assessment works.</p>
        </div>
        <Link to="/patient/new" className="btn-outline">Try an example</Link>
      </div>

      {stats && (
        <div className="grid gap-4 sm:grid-cols-3">
          <Stat label="Total assessments" value={stats.total} />
          <Stat label="Awaiting doctor review" value={stats.pending} />
          <Stat label="Avg. AI confidence" value={stats.total ? pct(stats.avg_confidence) : "–"} />
        </div>
      )}

      {stats && stats.total > 0 && (
        <div className="grid gap-4 lg:grid-cols-3">
          <div className="card"><h2 className="mb-2 font-semibold">Conditions</h2><CountBar data={stats.by_disease.filter((d) => d.count)} /></div>
          <div className="card"><h2 className="mb-2 font-semibold">Severity</h2><SeverityPie data={stats.by_severity} /></div>
          <div className="card"><h2 className="mb-2 font-semibold">Assessments over time</h2><TrendLine data={stats.per_day} /></div>
        </div>
      )}

      <div className="card">
        <h2 className="mb-3 font-semibold">Assessment history</h2>
        <CaseTable rows={rows} />
      </div>
    </div>
  );
}
