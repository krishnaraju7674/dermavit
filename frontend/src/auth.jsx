import { createContext, useContext, useEffect, useState } from "react";
import { api, getToken, setToken } from "./api";

const AuthCtx = createContext(null);
export const useAuth = () => useContext(AuthCtx);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(!!getToken());

  useEffect(() => {
    if (!getToken()) return;
    api.me().then(setUser).catch(() => setToken(null)).finally(() => setLoading(false));
  }, []);

  const signIn = ({ token, user }) => {
    if (!token || !["doctor", "patient"].includes(user?.role)) {
      throw new Error("Sign-in could not be completed. Reload this page and try again.");
    }
    setToken(token);
    setUser(user);
  };
  const signOut = () => {
    setToken(null);
    setUser(null);
  };

  return <AuthCtx.Provider value={{ user, setUser, loading, signIn, signOut }}>{children}</AuthCtx.Provider>;
}
