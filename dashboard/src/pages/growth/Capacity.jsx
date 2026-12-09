import { useEffect, useState } from "react";
import { api } from "../../api/client.js";
import { Stat } from "./GrowthCard.jsx";
import DataTable from "../../components/DataTable.jsx";

export default function Capacity() {
  const [occ, setOcc] = useState(null);
  const [demand, setDemand] = useState(null);
  useEffect(() => {
    api.get("/growth/capacity/occupancy").then(setOcc).catch(() => {});
    api.get("/growth/capacity/demand").then(setDemand).catch(() => {});
  }, []);
  if (!occ || !demand) return <p>Loading…</p>;
  return (
    <div>
      <h2>Capacity</h2>
      <DataTable
        columns={[
          { key: "specialist_id", label: "Specialist", render: (r) => r.specialist_id?.slice(0, 8) },
          { key: "bookings", label: "Bookings" },
          { key: "occupancy_pct", label: "Occupancy", render: (r) =>
            r.occupancy_pct !== null ? `${r.occupancy_pct}%` : "—" },
        ]}
        rows={occ.specialists} empty="No schedule data"
      />
      <h3 style={{ fontSize: 15, marginTop: 20 }}>Demand pattern</h3>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(200px,1fr))", gap: 12 }}>
        <Stat value={demand.busiest_hours.join(", ") || "—"} label="Busiest hours" />
        <Stat value={demand.quiet_hours.join(", ") || "—"} label="Quiet hours" />
        <Stat value={demand.quiet_days.join(", ") || "—"} label="Quiet days" />
      </div>
    </div>
  );
}
