import { useCallback, useEffect, useState } from "react";
import { api } from "../../api/client.js";
import DataTable from "../../components/DataTable.jsx";

export default function Retention() {
  const [seg, setSeg] = useState(null);
  const [msg, setMsg] = useState("");
  const load = useCallback(() => {
    api.get("/growth/retention/segments").then(setSeg).catch(() => {});
  }, []);
  useEffect(load, [load]);
  if (!seg) return <p>Loading…</p>;

  const createCampaign = async (segmentName) => {
    const name = prompt(`Campaign name for "${segmentName}" segment:`);
    if (!name) return;
    const text = prompt("Message text (only consented customers receive it):");
    if (!text) return;
    try {
      const p = new URLSearchParams({ name, segment_name: segmentName, message_text: text });
      await api.post(`/growth/retention/campaigns?${p}`);
      setMsg(`Campaign "${name}" created for ${segmentName}.`);
    } catch (e) { setMsg(e.message); }
  };

  return (
    <div>
      <h2>Retention</h2>
      {msg && <p style={{ color: "#10b981", fontSize: 13 }}>{msg}</p>}
      {["loyal", "regular", "at_risk", "one_time"].map((k) => (
        <div key={k} style={{ marginBottom: 18 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <h3 style={{ fontSize: 14, color: "#4c1d95", textTransform: "capitalize" }}>
              {k.replace("_", " ")} ({seg[k].length})
            </h3>
            {seg[k].length > 0 && (
              <button onClick={() => createCampaign(k)} style={{ cursor: "pointer",
                border: "1px solid #ddd", background: "#fff", borderRadius: 6, padding: "4px 10px", fontSize: 12 }}>
                Create return campaign
              </button>
            )}
          </div>
          <DataTable
            columns={[
              { key: "name", label: "Customer" },
              { key: "bookings", label: "Bookings" },
              { key: "days_since_last", label: "Days since last visit" },
            ]}
            rows={seg[k]} empty="Nobody in this segment yet"
          />
        </div>
      ))}
      <p style={{ fontSize: 12, color: "#888" }}>
        Campaigns message only customers who granted communication consent.
      </p>
    </div>
  );
}
