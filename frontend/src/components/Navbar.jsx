import Brand from "./Brand.jsx";
import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../auth.jsx";

export default function Navbar() {
  const { user, signOut } = useAuth();
  const nav = useNavigate();
  const link = ({ isActive }) =>
    `rounded-md px-3 py-1.5 text-sm font-medium ${isActive ? "bg-brand-100 text-brand-700" : "text-slate-600 hover:bg-slate-100"}`;

  return (
    <header className="portal-header">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <Brand />
        <nav className="flex items-center gap-1">
          <NavLink to="/" end className={link}>Home</NavLink>
          {user?.role === "patient" && (
            <>
              <NavLink to="/patient" end className={link}>Dashboard</NavLink>
              <NavLink to="/patient/new" className={link}>New assessment</NavLink>
              <NavLink to="/profile" className={link}>Profile</NavLink>
            </>
          )}
          {user?.role === "doctor" && <NavLink to="/doctor" className={link}>Doctor dashboard</NavLink>}
          {user ? (
            <button
              className="btn-outline ml-3"
              onClick={() => { signOut(); nav("/login"); }}
            >
              Sign out ({user.name.replace(/^Dr\.?\s*/i, "").split(" ")[0]})
            </button>
          ) : (
            <>
              <NavLink to="/login" className={link}>Sign In</NavLink>
              <NavLink to="/register" className={link}>Get Started →</NavLink>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
