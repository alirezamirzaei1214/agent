import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api/client.js";
import { useAuth } from "../auth/AuthContext.jsx";

export default function Login() {
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const { login } = useAuth();
  const nav = useNavigate();

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      const d = await api.post("/auth/login", { username, password });
      login(d.access_token, d.role, d.clinic_id);
      nav("/");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div style={{ minHeight: "100vh", display: "flex", alignItems: "center",
                  justifyContent: "center", background: "#1e1b2e", fontFamily: "sans-serif" }}>
      <form onSubmit={submit} style={{ background: "#fff", padding: 32, borderRadius: 16, width: 340 }}>
        <h2 style={{ margin: "0 0 6px", color: "#4c1d95" }}>💜 Clinic Platform</h2>
        <p style={{ color: "#888", fontSize: 13, margin: "0 0 20px" }}>Staff dashboard login</p>
        <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="Username"
          style={{ width: "100%", padding: 11, marginBottom: 10, borderRadius: 8,
                   border: "1px solid #ddd", boxSizing: "border-box" }} />
        <input value={password} onChange={(e) => setPassword(e.target.value)}
          type="password" placeholder="Password"
          style={{ width: "100%", padding: 11, marginBottom: 14, borderRadius: 8,
                   border: "1px solid #ddd", boxSizing: "border-box" }} />
        {error && <p style={{ color: "#ef4444", fontSize: 13 }}>{error}</p>}
        <button style={{ width: "100%", padding: 12, borderRadius: 8, border: "none",
                         background: "#7c3aed", color: "#fff", fontSize: 15, cursor: "pointer" }}>
          Log in
        </button>
        <p style={{ fontSize: 11, color: "#aaa", marginTop: 14 }}>Demo: admin / admin1234</p>
      </form>
    </div>
  );
}
