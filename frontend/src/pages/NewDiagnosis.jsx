import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth.jsx";
import { ErrorMsg } from "../components/ui.jsx";
import examples, { hasPhotos } from "../examples.js";

export default function NewDiagnosis() {
  const { user } = useAuth();
  const nav = useNavigate();
  const [meta, setMeta] = useState(null);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [vals, setVals] = useState({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.meta().then((m) => {
      setMeta(m);
      const init = { sex: user.profile?.sex || "other" };
      m.numeric_features.forEach((f) => (init[f.name] = f.name === "age" && user.profile?.age ? user.profile.age : f.default));
      m.binary_features.forEach((f) => (init[f.name] = 0));
      setVals(init);
    });
  }, [user]);

  const pick = (e) => {
    const f = e.target.files[0];
    if (!f) return;
    setFile(f);
    setPreview(URL.createObjectURL(f));
  };

  const [exName, setExName] = useState("");
  const loadExample = async (ex) => {
    setError("");
    try {
      const blob = await (await fetch(ex.image)).blob();
      const f = new File([blob], ex.image.split("/").pop(), { type: "image/png" });
      setFile(f);
      setPreview(URL.createObjectURL(f));
      setVals((v) => ({ ...v, ...ex.clinical }));
      setExName(ex.disease);
    } catch { setError("Could not load the example image."); }
  };

  const submit = async (e) => {
    e.preventDefault();
    if (!file) return setError("Please choose a skin-lesion image.");
    setBusy(true); setError("");
    try {
      const res = await api.predict(file, vals);
      nav(`/case/${res.id}`);
    } catch (err) { setError(err.message); setBusy(false); }
  };

  if (!meta) return <p className="text-slate-500">Loading form…</p>;

  return (
    <div className="space-y-6">
    <div><p className="eyebrow">Patient portal</p><h1>New skin assessment</h1><p className="mt-2 text-sm text-slate-500">Symptom and severity estimates rely on synthetic training data. Do not use its results for diagnosis or treatment.</p></div>
    <div className="card">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-lg font-semibold">Try an example case</h2>
        <p className="text-xs text-slate-400">{hasPhotos ? "Research photos" : "Synthetic illustrations"} with illustrative symptoms. Pick one, then press Run AI diagnosis.</p>
      </div>
      <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-8">
        {examples.map((ex) => (
          <button type="button" key={ex.disease} onClick={() => loadExample(ex)}
            className={`rounded-lg border p-2 text-center text-xs hover:border-brand-500 ${exName === ex.disease ? "border-brand-500 bg-brand-50" : "border-slate-200"}`}>
            <img src={ex.image} alt={ex.disease} className="mx-auto h-16 w-16 rounded object-cover" />
            <span className="mt-1 block font-medium leading-tight">{ex.disease}</span>
          </button>
        ))}
      </div>
      {exName && <p className="mt-3 text-sm text-brand-700">Loaded example: <b>{exName}</b>. Review the symptoms below, then submit.</p>}
    </div>
    <form onSubmit={submit} className="grid gap-6 lg:grid-cols-2">
      <div className="card space-y-4">
        <h2 className="text-lg font-semibold">1. Lesion image</h2>
        <label className="grid cursor-pointer place-items-center rounded-xl border-2 border-dashed border-slate-300 p-6 text-center hover:border-brand-500">
          {preview ? <img src={preview} alt="preview" className="max-h-64 rounded-lg" /> : (
            <span className="text-sm text-slate-500">Click to upload a clear, well-lit photo (JPG / PNG, max 10 MB)</span>
          )}
          <input type="file" accept="image/*" className="hidden" onChange={pick} />
        </label>
        <p className="text-xs text-slate-400">The image is resized, de-noised and normalised before it is fed to the Vision Transformer.</p>
      </div>

      <div className="card space-y-4">
        <h2 className="text-lg font-semibold">2. Clinical symptoms</h2>
        <div className="grid grid-cols-2 gap-3">
          {meta.numeric_features.map((f) => (
            <div key={f.name}>
              <label className="label">{f.label} {f.unit && <span className="text-slate-400">({f.unit})</span>}</label>
              <input className="input" type="number" step="any" min={f.min} max={f.max} value={vals[f.name] ?? ""}
                onChange={(e) => setVals({ ...vals, [f.name]: e.target.value })} />
            </div>
          ))}
          <div>
            <label className="label">Sex</label>
            <select className="input capitalize" value={vals.sex} onChange={(e) => setVals({ ...vals, sex: e.target.value })}>
              {meta.sex_options.map((s) => <option key={s}>{s}</option>)}
            </select>
          </div>
        </div>
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
          {meta.binary_features.map((f) => (
            <label key={f.name} className="flex items-center gap-2 text-sm">
              <input type="checkbox" className="h-4 w-4 rounded" checked={!!vals[f.name]}
                onChange={(e) => setVals({ ...vals, [f.name]: e.target.checked ? 1 : 0 })} />
              {f.label}
            </label>
          ))}
        </div>
      </div>

      <div className="lg:col-span-2 space-y-3">
        <ErrorMsg>{error}</ErrorMsg>
        <button className="btn w-full sm:w-auto" disabled={busy}>
          {busy ? "Analysing (ViT + Grad-CAM + SHAP)…" : "Run AI diagnosis"}
        </button>
      </div>
    </form>
    </div>
  );
}
