import { useEffect, useState } from "react";
import { api } from "../../api/client.js";
import { Stat } from "./GrowthCard.jsx";

export default function Performance() {
  const [d, setD] = useState(null);
  useEffect(() => { api.get("/growth/performance/trends").then(setD).catch(() => {}); }, []);
  if (!d) return <p>Loading…</p>;
  const c = d.current;
  const fmt = (p) => `£${((p || 0) / 100).toFixed(2)}`;
  return (
    <div>
      <h2>Performance</h2>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(160px,1fr))", gap: 12, marginBottom: 20 }}>
        <Stat value={c.bookings} label="Bookings (current half)" />
        <Stat value={c.confirmed} label="Confirmed" />
        <Stat value={fmt(c.revenue)} label="Verified revenue" />
        <Stat value={c.cancel_rate !== null ? `${(c.cancel_rate * 100).toFixed(0)}%` : "—"} label="Cancel rate" />
        <Stat value={`${c.new_customers}/${c.returning_customers}`} label="New / returning" />
      </div>
      <h3 style={{ fontSize: 15 }}>Change vs previous period</h3>
      <table style={{ width: "100%", borderCollapse: "collapse", background: "#fff", borderRadius: 10, fontSize: 14 }}>
        <thead><tr style={{ background: "#efeafd", textAlign: "left" }}>
          <th style={{ padding: 10 }}>Metric</th><th style={{ padding: 10 }}>Current</th>
          <th style={{ padding: 10 }}>Previous</th><th style={{ padding: 10 }}>Change</th>
        </tr></thead>
        <tbody>
          {Object.entries(d.delta).map(([k, v]) => (
            <tr key={k} style={{ borderTop: "1px solid #eee" }}>
              <td style={{ padding: "8px 10px" }}>{k}</td>
              <td style={{ padding: "8px 10px" }}>{k === "revenue" ? fmt(v.current) : v.current}</td>
              <td style={{ padding: "8px 10px" }}>{k === "revenue" ? fmt(v.previous) : v.previous}</td>
              <td style={{ padding: "8px 10px", color: (v.change_pct ?? 0) >= 0 ? "#10b981" : "#ef4444" }}>
                {v.change_pct === null ? "—" : `${v.change_pct > 0 ? "+" : ""}${v.change_pct}%`}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
