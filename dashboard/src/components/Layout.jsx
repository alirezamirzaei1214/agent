import { NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext.jsx";

const NAV = [
  { to: "/", label: "Today", end: true },
  { to: "/appointments", label: "Appointments" },
  { to: "/payments", label: "Payments" },
  { to: "/conversations", label: "Conversations" },
  { to: "/customers", label: "Customers" },
  { to: "/catalog", label: "Catalog" },
  { to: "/knowledge", label: "Knowledge" },
  { to: "/reports", label: "Reports" },
  { to: "/growth/performance", label: "📈 Performance" },
  { to: "/growth/lead-conversion", label: "📈 Lead conversion" },
  { to: "/growth/capacity", label: "📈 Capacity" },
  { to: "/growth/retention", label: "📈 Retention" },
  { to: "/growth/profitability", label: "📈 Profitability" },
  { to: "/growth/efficiency", label: "📈 Efficiency" },
  { to: "/growth/advisor", label: "🤖 Advisor" },
  { to: "/settings", label: "Settings" },
];

export default function Layout({ children }) {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  return (
    <div style={{ display: "flex", minHeight: "100vh", fontFamily: "sans-serif" }}>
      <aside style={{
        width: 210, background: "#1e1b2e", color: "#eee", padding: 16,
        display: "flex", flexDirection: "column", gap: 4,
      }}>
        <div style={{ fontWeight: 700, fontSize: 17, margin: "8px 0 20px" }}>
          💜 Clinic Platform
        </div>
        {NAV.map((n) => (
          <NavLink key={n.to} to={n.to} end={n.end} style={({ isActive }) => ({
            color: isActive ? "#fff" : "#b9b3cc", textDecoration: "none",
            padding: "9px 12px", borderRadius: 8,
            background: isActive ? "#7c3aed" : "transparent", fontSize: 14,
          })}>{n.label}</NavLink>
        ))}
        <div style={{ marginTop: "auto", fontSize: 12, color: "#b9b3cc" }}>
          <div>{user?.role}</div>
          <button onClick={() => { logout(); nav("/login"); }} style={{
            marginTop: 8, background: "none", border: "1px solid #555", color: "#eee",
            borderRadius: 6, padding: "6px 10px", cursor: "pointer",
          }}>Log out</button>
        </div>
      </aside>
      <main style={{ flex: 1, background: "#f6f5fa", padding: 24 }}>{children}</main>
    </div>
  );
}
