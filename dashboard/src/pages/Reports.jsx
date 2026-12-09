import { useEffect, useState } from "react";
import { api } from "../api/client.js";

export default function Reports() {
  const [weekly, setWeekly] = useState(null);
  const [audit, setAudit] = useState([]);
  useEffect(() => {
    api.get("/reports/weekly").then(setWeekly).catch(() => {});
    api.get("/reports/audit").then((d) => setAudit(d.items)).catch(() => {});
  }, []);
  if (!weekly) return <p>Loading…</p>;
  return (
    <div>
      <h2>Reports</h2>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(160px,1fr))", gap: 12, marginBottom: 24 }}>
        {[["Created (7d)", weekly.created], ["Confirmed", weekly.confirmed],
          ["Cancelled", weekly.cancelled], ["Cancel rate", weekly.cancel_rate ?? "—"]].map(([l, v]) => (
          <div key={l} style={{ background: "#fff", borderRadius: 10, padding: 18 }}>
            <div style={{ fontSize: 24, fontWeight: 700, color: "#4c1d95" }}>{v}</div>
            <div style={{ fontSize: 13, color: "#777" }}>{l}</div>
          </div>
        ))}
      </div>
      <h3 style={{ fontSize: 15 }}>Audit trail — every sensitive change with its reason</h3>
      <table style={{ width: "100%", borderCollapse: "collapse", background: "#fff", borderRadius: 10, fontSize: 13 }}>
        <thead><tr style={{ background: "#efeafd", textAlign: "left" }}>
          <th style={{ padding: 10 }}>When</th><th style={{ padding: 10 }}>Actor</th>
          <th style={{ padding: 10 }}>Action</th><th style={{ padding: 10 }}>Reason</th>
        </tr></thead>
        <tbody>
          {audit.map((a, i) => (
            <tr key={i} style={{ borderTop: "1px solid #eee" }}>
              <td style={{ padding: "8px 10px" }}>{new Date(a.created_at).toLocaleString("en-GB")}</td>
              <td style={{ padding: "8px 10px" }}>{a.actor}</td>
              <td style={{ padding: "8px 10px" }}>{a.action}</td>
              <td style={{ padding: "8px 10px" }}>{a.reason || "—"}</td>
            </tr>
          ))}
          {!audit.length && <tr><td colSpan="4" style={{ padding: 16, color: "#888", textAlign: "center" }}>No changes logged yet</td></tr>}
        </tbody>
      </table>
    </div>
  );
}
