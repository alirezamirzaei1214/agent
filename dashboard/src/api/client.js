const BASE = "/api";

async function request(path, options = {}) {
  const auth = JSON.parse(localStorage.getItem("auth") || "null");
  const res = await fetch(BASE + path, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(auth?.token ? { Authorization: `Bearer ${auth.token}` } : {}),
      ...(options.headers || {}),
    },
  });
  if (res.status === 401) {
    localStorage.removeItem("auth");
    window.location = "/login";
    throw new Error("Session expired");
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = data.detail || data;
    throw new Error(detail.message || JSON.stringify(detail));
  }
  return data;
}

export const api = {
  get: (p) => request(p),
  post: (p, body) => request(p, { method: "POST", body: JSON.stringify(body ?? {}) }),
  put: (p, body) => request(p, { method: "PUT", body: JSON.stringify(body ?? {}) }),
  del: (p) => request(p, { method: "DELETE" }),
};
