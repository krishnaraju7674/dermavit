import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth.jsx";
import { ProbabilityChart, ShapChart } from "../components/Charts.jsx";
import { ErrorMsg, SeverityBadge, StatusBadge, pct } from "../components/ui.jsx";

function ReviewPanel({ p, onDone }) {
  const [diag, setDiag] = useState(p.disease);
  const [notes, setNotes] = useState(p.doctor_notes || "");
  const [diseases, setDiseases] = useState([]);
  const [error, setError] = useState("");
  useEffect(() => { api.meta().then((m) => setDiseases(m.diseases)); }, []);

  const send = async (decision) => {
    setError("");
    try {
      onDone(await api.review(p.id, { decision, final_diagnosis: decision === "modify" ? diag : undefined, notes }));
    } catch (e) { setError(e.message); }
  };

  return (
    <div className="card space-y-3 border-brand-500">
      <h2 className="font-semibold">Doctor review</h2>
      <ErrorMsg>{error}</ErrorMsg>
      <div>
        <label className="label">Correct diagnosis (used if you choose “Modify”)</label>
        <select className="input" value={diag} onChange={(e) => setDiag(e.target.value)}>
          {diseases.map((d) => <option key={d}>{d}</option>)}
        </select>
      </div>
      <div><label className="label">Clinical notes</label><textarea className="input" rows={3} value={notes} onChange={(e) => setNotes(e.target.value)} /></div>
      <div className="flex flex-wrap gap-2">
        <button className="btn" onClick={() => send("approve")}>Approve AI diagnosis</button>
        <button className="btn-outline" onClick={() => send("modify")}>Modify diagnosis</button>
        <button className="btn-outline text-red-600" onClick={() => send("reject")}>Reject</button>
      </div>
    </div>
  );
}

export default function PredictionDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const [p, setP] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => { api.prediction(id).then(setP).catch((e) => setError(e.message)); }, [id]);

  if (error) return <ErrorMsg>{error}</ErrorMsg>;
  if (!p) return <p className="text-slate-500">Loading…</p>;
  const rec = p.recommendations;
  const back = user.role === "doctor" ? "/doctor" : "/patient";

  return (
    <div className="space-y-5">
      <Link to={back} className="text-sm text-brand-600 hover:underline">← Back</Link>

      {p.demo_model && (
        <div className="rounded-lg bg-amber-50 px-4 py-2 text-sm text-amber-800">
          Model <b>{p.model_version}</b> is for research only. Symptoms and severity rely on synthetic training data. Results are not clinically validated.
        </div>
      )}

      <div className="card flex flex-wrap items-center gap-4">
        <div>
          <p className="text-xs uppercase text-slate-400">AI diagnosis</p>
          <p className="text-2xl font-bold">{p.disease}</p>
          <p className="text-sm text-slate-500">Confidence {pct(p.confidence)}</p>
        </div>
        <div>
          <p className="text-xs uppercase text-slate-400">Predicted severity</p>
          <SeverityBadge value={p.severity} /> <span className="text-sm text-slate-500">{pct(p.severity_confidence)}</span>
        </div>
        <div>
          <p className="text-xs uppercase text-slate-400">Review status</p>
          <StatusBadge value={p.status} />
        </div>
        <div className="ml-auto text-right text-sm text-slate-500">
          <p>Patient: {p.patient.name}</p>
          <p>{new Date(p.created_at).toLocaleString()}</p>
        </div>
      </div>

      {p.status !== "pending" && (
        <div className="card bg-slate-50">
          <p className="text-sm"><b>Dr. {p.doctor?.replace(/^Dr\.?\s*/, "")}</b> {p.status} this case.
            {p.final_diagnosis && <> Final diagnosis: <b>{p.final_diagnosis}</b>.</>}</p>
          {p.doctor_notes && <p className="mt-1 text-sm text-slate-600">“{p.doctor_notes}”</p>}
        </div>
      )}

      <div className="grid gap-5 lg:grid-cols-2">
        <div className="card">
          <h2 className="mb-3 font-semibold">Image &amp; Grad-CAM explanation</h2>
          <div className="grid grid-cols-2 gap-3">
            <figure><img src={p.image_url} alt="uploaded lesion" className="aspect-square w-full rounded-lg object-cover" /><figcaption className="mt-1 text-center text-xs text-slate-500">Uploaded</figcaption></figure>
            <figure>
              {p.heatmap_url
                ? <img src={p.heatmap_url} alt="Grad-CAM heat-map" className="aspect-square w-full rounded-lg object-cover" />
                : <div className="grid aspect-square place-items-center rounded-lg bg-slate-100 text-xs text-slate-400">Unavailable</div>}
              <figcaption className="mt-1 text-center text-xs text-slate-500">Grad-CAM (red = most influential)</figcaption>
            </figure>
          </div>
        </div>

        <div className="card">
          <h2 className="mb-1 font-semibold">Disease probabilities</h2>
          <ProbabilityChart data={p.disease_probs} highlight={p.disease} />
        </div>
      </div>

      <div className="card">
        <h2 className="font-semibold">SHAP – how the symptoms influenced “{p.disease}”</h2>
        <p className="mb-2 text-xs text-slate-500">Green bars push the prediction toward this disease, red bars push it away.</p>
        {p.shap.length ? <ShapChart rows={p.shap} /> : <p className="text-sm text-slate-400">SHAP values unavailable.</p>}
      </div>

      <div className="card space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="font-semibold">Clinical decision support</h2>
          <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${rec.urgency === "Urgent" ? "bg-red-100 text-red-700" : "bg-slate-100 text-slate-600"}`}>{rec.urgency}</span>
        </div>
        <p className="text-sm text-slate-600">{rec.summary}</p>
        {rec.red_flags.length > 0 && (
          <div className="rounded-lg bg-red-50 p-3 text-sm text-red-800">
            <p className="font-semibold">Red flags</p>
            <ul className="ml-5 list-disc">{rec.red_flags.map((r) => <li key={r}>{r}</li>)}</ul>
          </div>
        )}
        <div className="grid gap-4 md:grid-cols-2">
          <div><h3 className="mb-1 text-sm font-semibold">Recommended actions</h3><ul className="ml-5 list-disc text-sm text-slate-600">{rec.recommended_actions.map((r) => <li key={r}>{r}</li>)}</ul></div>
          <div><h3 className="mb-1 text-sm font-semibold">Treatment considerations</h3><ul className="ml-5 list-disc text-sm text-slate-600">{rec.medication_considerations.map((r) => <li key={r}>{r}</li>)}</ul></div>
        </div>
        <p className="text-sm"><b>Follow-up:</b> {rec.follow_up}</p>
        <p className="text-xs text-slate-400">{rec.disclaimer}</p>
      </div>

      {user.role === "doctor" && <ReviewPanel p={p} onDone={setP} />}
    </div>
  );
}
