import { useState } from "react";
import { api } from "../api";
import { useAuth } from "../auth.jsx";
import { ErrorMsg } from "../components/ui.jsx";

export default function Profile() {
  const { user, setUser } = useAuth();
  const p = user.profile || {};
  const [f, setF] = useState({ age: p.age ?? "", sex: p.sex ?? "", phone: p.phone ?? "", medical_history: p.medical_history ?? "" });
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  const save = async (e) => {
    e.preventDefault();
    setError(""); setMsg("");
    try {
      const u = await api.updateProfile({
        age: f.age === "" ? null : Number(f.age), sex: f.sex || null,
        phone: f.phone || null, medical_history: f.medical_history || null,
      });
      setUser(u); setMsg("Profile saved.");
    } catch (err) { setError(err.message); }
  };

  return (
    <form onSubmit={save} className="card mx-auto max-w-lg space-y-4">
      <h1 className="text-xl font-bold">Patient profile</h1>
      <p className="text-sm text-slate-500">{user.name} · {user.email}</p>
      <ErrorMsg>{error}</ErrorMsg>
      {msg && <p className="rounded-lg bg-green-50 px-3 py-2 text-sm text-green-700">{msg}</p>}
      <div className="grid grid-cols-2 gap-3">
        <div><label className="label">Age</label><input className="input" type="number" min="0" max="120" value={f.age} onChange={set("age")} /></div>
        <div>
          <label className="label">Sex</label>
          <select className="input" value={f.sex} onChange={set("sex")}>
            <option value="">–</option><option>male</option><option>female</option><option>other</option>
          </select>
        </div>
      </div>
      <div><label className="label">Phone</label><input className="input" value={f.phone} onChange={set("phone")} /></div>
      <div><label className="label">Medical history / allergies</label><textarea className="input" rows={4} value={f.medical_history} onChange={set("medical_history")} /></div>
      <button className="btn">Save profile</button>
    </form>
  );
}
