const configuredOrigin = import.meta.env.VITE_API_ORIGIN?.replace(/\/$/, "") || "";
// Use the same-origin gateway on Vercel, including preview domains.
const gateway = configuredOrigin === "https://dermavit-api.onrender.com" &&
  window.location.hostname.endsWith(".vercel.app");
const origin = gateway ? "" : configuredOrigin;
export const apiUrl = path => origin + path;

// Tiny fetch wrapper. JWT is kept in localStorage.
const TOKEN_KEY = "dermaxai_token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);
export const setToken = (t) => (t ? localStorage.setItem(TOKEN_KEY, t) : localStorage.removeItem(TOKEN_KEY));

async function request(path, { method = "GET", body, form } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  let payload;
  if (form) payload = form;
  else if (body) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }
  const options = { method, headers, body: payload };
  const login = path === "/api/auth/login";
  const retryable = login || method === "GET";
  const attempts = retryable ? (login ? 5 : 2) : 1;
  let res;
  for (let index = 0; index < attempts; index++) {
    const url = gateway && (form || (retryable && index % 2)) ? configuredOrigin + path : apiUrl(path);
    try {
      res = await fetch(url, {
        ...options,
        cache: "no-store",
        signal: AbortSignal.timeout?.(retryable ? 25000 : 180000),
      });
      if (res.status < 500 && res.headers.get("content-type")?.includes("application/json")) break;
      if (res.status === 413) throw new RangeError("This file is too large. Choose a smaller image.");
    } catch (err) {
      if (err instanceof RangeError) throw err;
    }
    if (index + 1 === attempts || navigator.onLine === false) {
      throw new Error(navigator.onLine === false
        ? "You appear to be offline. Check your connection and try again."
        : "The server is temporarily unavailable. Please try again in a minute.");
    }
    await new Promise(resolve => setTimeout(resolve, 2000 * (index + 1)));
  }
  if (!res.ok) {
    let msg = res.statusText;
    try {
      const j = await res.json();
      msg = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail);
    } catch { /* ignore */ }
    const err = new Error(msg);
    err.status = res.status;
    throw err;
  }
  const data = await res.json();
  if (origin && path.startsWith("/api/predictions")) {
    for (const row of Array.isArray(data) ? data : [data]) {
      for (const key of ["image_url", "heatmap_url"]) {
        if (row?.[key]?.startsWith("/files/")) row[key] = apiUrl(row[key]);
      }
    }
  }
  return data;
}

export const api = {
  login: (email, password) => request("/api/auth/login", { method: "POST", body: { email, password } }),
  register: (data) => request("/api/auth/register", { method: "POST", body: data }),
  me: () => request("/api/auth/me"),
  updateProfile: (data) => request("/api/profile", { method: "PUT", body: data }),
  meta: () => request("/api/meta"),
  predict: (file, clinical) => {
    const form = new FormData();
    form.append("image", file);
    form.append("clinical", JSON.stringify(clinical));
    return request("/api/predictions", { method: "POST", form });
  },
  predictions: (status) => request("/api/predictions" + (status ? `?status=${status}` : "")),
  prediction: (id) => request(`/api/predictions/${id}`),
  review: (id, data) => request(`/api/predictions/${id}/review`, { method: "POST", body: data }),
  analytics: () => request("/api/analytics"),
};

