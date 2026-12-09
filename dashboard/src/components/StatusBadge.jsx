const COLORS = {
  temp: "#f59e0b", confirmed: "#10b981", cancelled: "#ef4444", done: "#6366f1",
  pending: "#f59e0b", gateway_verified: "#10b981", manual_verified: "#10b981",
  rejected: "#ef4444", open: "#ef4444", in_progress: "#f59e0b", resolved: "#10b981",
  active: "#10b981", closed: "#888",
};

export default function StatusBadge({ status }) {
  const color = COLORS[status] || "#888";
  return (
    <span style={{
      background: color + "22", color, border: `1px solid ${color}55`,
      padding: "2px 10px", borderRadius: 999, fontSize: 12, fontWeight: 600,
    }}>{status.replace("_", " ")}</span>
  );
}
