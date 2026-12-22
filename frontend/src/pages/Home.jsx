import { Link } from "react-router-dom";
import { useAuth } from "../auth.jsx";
import examples, { hasPhotos } from "../examples.js";

const STEPS = [
  { n: "1", t: "Upload", d: "Add a clear photo of the skin lesion and tick the symptoms you have." },
  { n: "2", t: "AI analysis", d: "A Vision Transformer reads the image and a small network reads the symptoms; both are fused into one prediction." },
  { n: "3", t: "See why", d: "Grad-CAM highlights the skin region used, and SHAP shows which symptoms mattered most." },
  { n: "4", t: "Doctor review", d: "A doctor confirms or corrects the AI result and adds notes." },
];

const FEATURES = [
  ["Multimodal", "Image + clinical symptoms together, not image alone."],
  ["Explainable", "Grad-CAM heatmaps and SHAP symptom contributions on every result."],
  ["Decision support", "Rule-based clinical advice, severity grade and isolation guidance."],
  ["Human in the loop", "Every case can be reviewed and signed off by a doctor."],
];

export default function Home() {
  const { user } = useAuth();
  const dash = user ? (user.role === "doctor" ? "/doctor" : "/patient") : "/login";

  return (
    <div className="space-y-12">
      <section className="card portal-intro px-6 py-14 text-center text-white sm:px-12">
        <p className="mb-3 inline-block rounded-full bg-white/15 px-3 py-1 text-xs font-medium">Skin assessment portal</p>
        <h1 className="mx-auto max-w-3xl text-3xl font-bold leading-tight sm:text-4xl">
          DermaViT XAI
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-brand-100">
          Upload a skin-lesion photo with symptoms, get an AI assessment that shows <em>why</em> it decided,
          and have a doctor review it.
        </p>
        <div className="mt-8 flex flex-wrap justify-center gap-3">
          {user ? (
            <Link to={dash} className="rounded-lg bg-white px-5 py-2.5 font-semibold text-brand-700 hover:bg-brand-50">
              Go to my dashboard
            </Link>
          ) : (
            <>
              <Link to="/register" className="rounded-lg bg-white px-5 py-2.5 font-semibold text-brand-700 hover:bg-brand-50">Create account</Link>
              <Link to="/login" className="rounded-lg border border-white/60 px-5 py-2.5 font-semibold hover:bg-white/10">Log in</Link>
            </>
          )}
          {user?.role === "patient" && (
            <Link to="/patient/new" className="rounded-lg border border-white/60 px-5 py-2.5 font-semibold hover:bg-white/10">
              Try an example case
            </Link>
          )}
        </div>
      </section>

      <section>
        <h2 className="mb-4 text-center text-xl font-semibold">How it works</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {STEPS.map((s) => (
            <div key={s.n} className="card">
              <span className="grid h-8 w-8 place-items-center rounded-full bg-brand-100 font-bold text-brand-700">{s.n}</span>
              <h3 className="mt-3 font-semibold">{s.t}</h3>
              <p className="mt-1 text-sm text-slate-500">{s.d}</p>
            </div>
          ))}
        </div>
      </section>

      <section>
        <h2 className="mb-4 text-center text-xl font-semibold">What makes it different</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map(([t, d]) => (
            <div key={t} className="card"><h3 className="font-semibold text-brand-700">{t}</h3><p className="mt-1 text-sm text-slate-500">{d}</p></div>
          ))}
        </div>
      </section>

      <section>
        <h2 className="mb-1 text-center text-xl font-semibold">Diseases covered</h2>
        <p className="mb-4 text-center text-sm text-slate-500">{hasPhotos ? "Research photographs" : "Synthetic illustrations"} with illustrative case details.</p>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          {examples.map((e) => (
            <div key={e.disease} className="card flex flex-col items-center p-3 text-center">
              <img src={e.image} alt={e.disease} className="h-24 w-24 rounded-lg object-cover" style={{ imageRendering: "auto" }} />
              <p className="mt-2 text-sm font-medium">{e.disease}</p>
            </div>
          ))}
        </div>
      </section>


    </div>
  );
}
