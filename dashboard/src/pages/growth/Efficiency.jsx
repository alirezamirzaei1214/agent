import { useEffect, useState } from "react";
import { api } from "../../api/client.js";
import { Stat } from "./GrowthCard.jsx";

export default function Efficiency() {
  const [d, setD] = useState(null);
  useEffect(() => { api.get("/growth/efficiency").then(setD).catch(() => {}); }, []);
  if (!d) return <p>Loading…</p>;
  return (
    <div>
      <h2>Efficiency</h2>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(160px,1fr))", gap: 12, marginBottom: 20 }}>
        <Stat value={d.automation.automation_rate !== null ? `${d.automation.automation_rate}%` : "—"} label="Automation rate" />
        <Stat value={d.time_saved.hours_saved ?? 0} label="Hours saved (est.)" />
        <Stat value={d.automation.human_handoffs} label="Human handoffs" />
        <Stat value={d.pending.open_handoffs} label="Open handoffs" />
        <Stat value={d.pending.payments_awaiting_verification} label="Payments to verify" />
        <Stat value={d.pending.failed_notifications} label="Failed notifications" />
      </div>
      <p style={{ fontSize: 12, color: "#888" }}>{d.time_saved.note}</p>
    </div>
  );
}
