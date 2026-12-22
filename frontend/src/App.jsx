import { lazy, Suspense } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import Landing from "./pages/Landing.jsx";
import Navbar from "./components/Navbar.jsx";
import { useAuth } from "./auth.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import NewDiagnosis from "./pages/NewDiagnosis.jsx";
import Profile from "./pages/Profile.jsx";
import HomePage from "./pages/Home.jsx";

// Load the chart library only when an authenticated page needs it.
const PatientDashboard = lazy(() => import("./pages/PatientDashboard.jsx"));
const DoctorDashboard = lazy(() => import("./pages/DoctorDashboard.jsx"));
const PredictionDetail = lazy(() => import("./pages/PredictionDetail.jsx"));

function Protected({ role, children }) {
  const { user, loading } = useAuth();
  if (loading) return <p className="p-10 text-center text-slate-500">Loading…</p>;
  if (!user) return <Navigate to="/login" replace />;
  if (role && user.role !== role) return <Navigate to="/" replace />;
  return <Suspense fallback={<p className="p-10 text-center text-slate-500">Loading…</p>}>{children}</Suspense>;
}

export default function App() {
  const { user, loading } = useAuth();
  const { pathname } = useLocation();
  if (loading) return <div className="portal p-10" role="status">Loading your account…</div>;
  if (user && ["/login", "/register"].includes(pathname)) return <Navigate replace to={user.role === "doctor" ? "/doctor" : "/patient"} />;
  if (pathname === "/" && !user) return <Landing />;
  return (
    <div className="portal">
      <Navbar />
      <main className="mx-auto max-w-6xl px-4 py-6">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/patient" element={<Protected role="patient"><PatientDashboard /></Protected>} />
          <Route path="/patient/new" element={<Protected role="patient"><NewDiagnosis /></Protected>} />
          <Route path="/profile" element={<Protected role="patient"><Profile /></Protected>} />
          <Route path="/doctor" element={<Protected role="doctor"><DoctorDashboard /></Protected>} />
          <Route path="/case/:id" element={<Protected><PredictionDetail /></Protected>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>

    </div>
  );
}

