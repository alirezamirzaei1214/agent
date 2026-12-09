import { useEffect, useState } from "react";
import { api } from "../api/client.js";
import DataTable from "../components/DataTable.jsx";
import StatusBadge from "../components/StatusBadge.jsx";

export default function Today() {
  const [snap, setSnap] = useState(null);
  useEffect(() => { api.get("/reports/today").then(setSnap).catch(() => {}); }, []);
  if (!snap) return <p>Loading…</p>;
  return (
    <div>
      <h2>Today at a glance</h2>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(180px,1fr))", gap: 12, marginBottom: 20 }}>
        {[["Appointments today", snap.appointments_today], ["Pending payments", snap.pending_payments],
          ["Open handoffs", snap.open_handoffs], ["Unpaid temp bookings", snap.temp_bookings_unpaid]].map(([label, v]) => (
          <div key={label} style={{ background: "#fff", borderRadius: 10, padding: 18 }}>
            <div style={{ fontSize: 26, fontWeight: 700, color: "#4c1d95" }}>{v}</div>
            <div style={{ fontSize: 13, color: "#777" }}>{label}</div>
          </div>
        ))}
      </div>
      <h3 style={{ fontSize: 15 }}>Upcoming appointments</h3>
      <DataTable
        columns={[
          { key: "time", label: "Time", render: (r) => new Date(r.time).toLocaleString("en-GB", { weekday: "short", hour: "2-digit", minute: "2-digit" }) },
          { key: "status", label: "Status", render: (r) => <StatusBadge status={r.status} /> },
          { key: "customer_id", label: "Customer", render: (r) => r.customer_id?.slice(0, 8) },
        ]}
        rows={snap.appointments}
      />
    </div>
  );
}
