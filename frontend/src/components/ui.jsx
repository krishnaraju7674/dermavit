import { Link } from "react-router-dom";

export const pct = (v) => `${(v * 100).toFixed(1)}%`;

const SEV = { Mild: "bg-green-100 text-green-700", Moderate: "bg-amber-100 text-amber-700", Severe: "bg-red-100 text-red-700" };
const STATUS = {
  pending: "bg-slate-100 text-slate-600",
  approved: "bg-green-100 text-green-700",
  modified: "bg-blue-100 text-blue-700",
  rejected: "bg-red-100 text-red-700",
};

export const SeverityBadge = ({ value }) => (
  <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${SEV[value] || ""}`}>{value}</span>
);
export const StatusBadge = ({ value }) => (
  <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${STATUS[value] || ""}`}>
    {value === "pending" ? "awaiting doctor" : value}
  </span>
);

export const Stat = ({ label, value, hint }) => (
  <div className="card stat-card">
    <p className="text-sm text-slate-500">{label}</p>
    <p className="mt-1 text-3xl font-bold text-slate-800">{value}</p>
    {hint && <p className="mt-1 text-xs text-slate-400">{hint}</p>}
  </div>
);

export const ErrorMsg = ({ children }) =>
  children ? <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{children}</p> : null;

export function CaseTable({ rows, showPatient }) {
  if (!rows.length) return <p className="py-8 text-center text-sm text-slate-400">No cases yet.</p>;
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="text-xs uppercase text-slate-400">
          <tr>
            <th className="py-2 pr-3">Image</th>
            {showPatient && <th className="pr-3">Patient</th>}
            <th className="pr-3">AI prediction</th>
            <th className="pr-3">Severity</th>
            <th className="pr-3">Status</th>
            <th className="pr-3">Date</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.id} className="border-t border-slate-100">
              <td className="py-2 pr-3"><img src={r.image_url} className="h-12 w-12 rounded-lg object-cover" alt="" /></td>
              {showPatient && <td className="pr-3">{r.patient.name}</td>}
              <td className="pr-3">
                <span className="font-medium">{r.disease}</span>
                <span className="ml-1 text-xs text-slate-400">{pct(r.confidence)}</span>
              </td>
              <td className="pr-3"><SeverityBadge value={r.severity} /></td>
              <td className="pr-3"><StatusBadge value={r.status} /></td>
              <td className="pr-3 text-slate-500">{new Date(r.created_at).toLocaleDateString()}</td>
              <td><Link className="font-medium text-brand-600 hover:underline" to={`/case/${r.id}`}>Open</Link></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
