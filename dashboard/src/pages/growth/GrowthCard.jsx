export default function GrowthCard({ title, children }) {
  return (
    <div style={{ background: "#fff", borderRadius: 10, padding: 16, marginBottom: 16 }}>
      <h3 style={{ margin: "0 0 10px", fontSize: 15, color: "#4c1d95" }}>{title}</h3>
      {children}
    </div>
  );
}

export function Stat({ value, label }) {
  return (
    <div style={{ background: "#fff", borderRadius: 10, padding: 16 }}>
      <div style={{ fontSize: 24, fontWeight: 700, color: "#4c1d95" }}>{value ?? "—"}</div>
      <div style={{ fontSize: 12, color: "#777" }}>{label}</div>
    </div>
  );
}

export function NoData({ issues }) {
  return (
    <div style={{ background: "#fff7ed", border: "1px solid #fdba74", borderRadius: 8,
                  padding: 12, fontSize: 13, color: "#9a3412" }}>
      ⚠ Not enough data{issues?.length ? `: ${issues.join("; ")}` : ""} — no estimates shown.
    </div>
  );
}
