import { useCallback, useState } from "react";
import { api } from "../../api/client.js";
import { NoData } from "./GrowthCard.jsx";

export default function Profitability() {
  const [margin, setMargin] = useState(null);
  const [opps, setOpps] = useState(null);
  const [costs, setCosts] = useState([]);
  const load = useCallback(() => {
    api.get("/growth/profitability/margin").then(setMargin).catch(() => {});
    api.get("/growth/profitability/opportunities").then(setOpps).catch(() => {});
    api.get("/growth/profitability/costs").then((d) => setCosts(d.months || [])).catch(() => {});
  }, []);
  useState(() => { load(); }, []);
  const addCost = async () => {
    const amount = prompt("Cost amount in pence (e.g. 50000 = £500):");
    if (!amount) return;
    const period = prompt("Period YYYY-MM (e.g. 2026-12):");
    if (!period) return;
    const p = new URLSearchParams({ amount, period });
    try { await api.post(`/growth/profitability/costs?${p}`); load(); }
    catch (e) { alert(e.message); }
  };
  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2>Profitability</h2>
        <button onClick={addCost} style={{ padding: "7px 14px", borderRadius: 8,
          border: "none", background: "#7c3aed", color: "#fff", cursor: "pointer" }}>+ Add cost</button>
      </div>
      {margin && !margin.sufficient && <NoData issues={margin.issues} />}
      {margin?.sufficient && (
        <div style={{ background: "#fff", borderRadius: 10, padding: 16, marginBottom: 16 }}>
          <p style={{ margin: 0, fontSize: 14 }}>{margin.message} Confidence: {margin.confidence}</p>
        </div>
      )}
      {opps && (
        <div style={{ background: "#fff", borderRadius: 10, padding: 16 }}>
          <h3 style={{ fontSize: 15, margin: "0 0 10px" }}>Top services (evidence-based)</h3>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
            <tbody>
              {opps.top_services.map((s, i) => (
                <tr key={i} style={{ borderTop: "1px solid #eee" }}>
                  <td style={{ padding: "8px 10px" }}>{s.service_id.slice(0, 8)}</td>
                  <td style={{ padding: "8px 10px" }}>{s.bookings} bookings</td>
                  <td style={{ padding: "8px 10px", color: "#888" }}>{s.note}</td>
                </tr>
              ))}
              {!opps.top_services.length && <tr><td style={{ padding: 14, color: "#888" }}>No booking data yet</td></tr>}
            </tbody>
          </table>
        </div>
      )}
      {costs.length > 0 && (
        <>
          <h3 style={{ fontSize: 15, marginTop: 20 }}>Cost trend</h3>
          <table style={{ width: "100%", borderCollapse: "collapse", background: "#fff", borderRadius: 10, fontSize: 13 }}>
            <tbody>
              {costs.map((c) => (
                <tr key={c.period} style={{ borderTop: "1px solid #eee" }}>
                  <td style={{ padding: "8px 10px" }}>{c.period}</td>
                  <td style={{ padding: "8px 10px" }}>£{(c.total / 100).toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}
