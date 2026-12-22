import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";
import { ErrorMsg } from "../components/ui.jsx";

export default function Register() {
  const [f, setF] = useState({ name: "", email: "", password: "", role: "patient", doctor_code: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const nav = useNavigate();
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    if (f.name.trim().length < 2) return setError("Enter your full name.");
    setBusy(true); setError("");
    try {
      const result = await api.register({ ...f, name: f.name.trim(), email: f.email.trim(), doctor_code: f.role === "doctor" ? f.doctor_code : undefined });
      if (!result?.registered && !result?.user) throw new Error("Registration could not be confirmed. Try signing in.");
      nav("/login", { replace: true, state: { registeredEmail: f.email.trim() } });
    } catch (err) { setError(err.status === 409 ? "This email is already registered. Sign in below." : err.message); } finally { setBusy(false); }
  };

  return (
    <form onSubmit={submit} className="card account-panel mx-auto mt-10 max-w-md space-y-4">
      <div><p className="eyebrow">DermaViT XAI</p><h1>Create account</h1><p className="text-sm text-slate-500">After registration, sign in to open your dashboard.</p></div>
      <ErrorMsg>{error}</ErrorMsg>
      <div><label className="label" htmlFor="name">Full name</label><input id="name" className="input" autoComplete="name" maxLength={120} required value={f.name} onChange={set("name")} /></div>
      <div><label className="label" htmlFor="email">Email</label><input id="email" className="input" type="email" autoComplete="email" required value={f.email} onChange={set("email")} /></div>
      <div><label className="label" htmlFor="password">Password (6–100 characters)</label><input id="password" className="input" type="password" autoComplete="new-password" minLength={6} maxLength={100} required value={f.password} onChange={set("password")} /></div>
      <div>
        <label className="label" htmlFor="role">I am a</label><select id="role" className="input" value={f.role} onChange={set("role")}>
          <option value="patient">Patient</option>
          <option value="doctor">Doctor</option>
        </select>
      </div>
      {f.role === "doctor" && (
        <div>
          <label className="label" htmlFor="doctor_code">Doctor invite code</label><input id="doctor_code" className="input" value={f.doctor_code} onChange={set("doctor_code")} required type="password" autoComplete="off" placeholder="Enter your invitation code" />
        </div>
      )}
      <button className="btn w-full" disabled={busy}>{busy ? "Creating…" : "Create account"}</button>
      <p className="text-center text-sm text-slate-500">Have an account? <Link className="text-brand-600 hover:underline" to="/login">Sign in</Link></p>
    </form>
  );
}
