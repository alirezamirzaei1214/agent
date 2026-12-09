import { useEffect, useState } from "react";
import { api } from "../../api/client.js";
import { Stat } from "./GrowthCard.jsx";
import DataTable from "../../components/DataTable.jsx";

export default function LeadConversion() {
  const [funnel, setFunnel] = useState(null);
  const [followups, setFollowups] = useState([]);
  useEffect(() => {
    api.get("/growth/lead-conversion/funnel").then(setFunnel).catch(() => {});
    api.get("/growth/lead-conversion/followups").then(setFollowups).catch(() => {});
  }, []);
  if (!funnel) return <p>Loading…</p>;
  return (
    <div>
      <h2>Lead conversion</h2>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(160px,1fr))", gap: 12, marginBottom: 20 }}>
        {funnel.stages.map((s) => <Stat key={s.stage} value={s.count} label={s.stage} />)}
      </div>
      <h3 style={{ fontSize: 15 }}>Follow-up list (asked but never booked)</h3>
      <DataTable
        columns={[
          { key: "interest", label: "Interest", render: (r) => r.interest || "—" },
          { key: "channel", label: "Channel" },
          { key: "days_waiting", label: "Days waiting" },
          { key: "suggested_action", label: "Next action" },
        ]}
        rows={followups} empty="No stale leads — great!"
      />
    </div>
  );
}
