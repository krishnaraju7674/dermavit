import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../auth.jsx";
import { ErrorMsg } from "../components/ui.jsx";

export default function Login() {
  const { state } = useLocation();
  const [email, setEmail] = useState(state?.registeredEmail || "");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [waiting, setWaiting] = useState(false);
  const { signIn } = useAuth();
  const nav = useNavigate();

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    const timer = setTimeout(() => setWaiting(true), 4000);
    setError("");
    try {
      const result = await api.login(email.trim(), password);
      signIn(result);
      nav(result.user.role === "doctor" ? "/doctor" : "/patient", { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      clearTimeout(timer);
      setWaiting(false);
      setBusy(false);
    }
  };

  return (
    <form onSubmit={submit} className="card account-panel mx-auto max-w-md space-y-4">
      <div>
        <p className="eyebrow">DermaViT XAI</p>
        <h1>Sign in</h1>
        {state?.registeredEmail === email && !error
          ? <p role="status" className="account-success">Account created. Enter your password to sign in.</p>
          : <p className="text-sm text-slate-500">Sign in to access your dashboard.</p>}
      </div>
      {waiting && <p role="status" className="text-sm text-slate-500">Waiting for the server to respond. This can take a minute. Please keep this page open.</p>}
      <ErrorMsg>{error}</ErrorMsg>
      <div>
        <label className="label" htmlFor="email">Email</label>
        <input id="email" className="input" type="email" autoComplete="username" required value={email} onChange={e => setEmail(e.target.value)} />
      </div>
      <div>
        <label className="label" htmlFor="password">Password</label>
        <input id="password" className="input" type="password" autoComplete="current-password" required value={password} onChange={e => setPassword(e.target.value)} />
      </div>
      <button className="btn w-full" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
      <p className="text-center text-sm text-slate-500">New to DermaViT? <Link className="text-brand-600 hover:underline" to="/register">Create account</Link></p>
    </form>
  );
}
