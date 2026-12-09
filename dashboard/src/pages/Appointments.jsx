import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client.js";
import CalendarView from "../components/CalendarView.jsx";
import ConfirmDialog from "../components/ConfirmDialog.jsx";
import DataTable from "../components/DataTable.jsx";
import FilterBar from "../components/FilterBar.jsx";
import StatusBadge from "../components/StatusBadge.jsx";

const STATUS_OPTS = ["temp", "confirmed", "cancelled", "done", "no_show"];

export default function Appointments() {
  const [rows, setRows] = useState([]);
  const [filters, setFilters] = useState({ status: "" });
  const [view, setView] = useState("list");
  const [dialog, setDialog] = useState(null); // {id, action}

  const load = useCallback(() => {
    const p = new URLSearchParams();
    if (filters.status) p.set("status", filters.status);
    api.get(`/bookings?${p}`).then((d) => setRows(d.items)).catch(() => {});
  }, [filters]);
  useEffect(load, [load]);

  const doAction = async (action, reason) => {
    try {
      if (action === "cancel") await api.postParams(`/bookings/${dialog.id}/cancel`, { reason });
      if (action === "confirm") await api.post(`/bookings/${dialog.id}/confirm`);
      setDialog(null); load();
    } catch (e) { alert(e.message); setDialog(null); }
  };

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2>Appointments</h2>
        <button onClick={() => setView(view === "list" ? "calendar" : "list")}
          style={{ padding: "7px 14px", borderRadius: 8, border: "1px solid #ddd", background: "#fff", cursor: "pointer" }}>
          {view === "list" ? "📅 Calendar view" : "☰ List view"}
        </button>
      </div>
      <FilterBar filters={[{ key: "status", label: "Status", options: STATUS_OPTS }]} value={filters} onChange={setFilters} />
      {view === "calendar" ? <CalendarView appointments={rows} /> : (
        <DataTable
          columns={[
            { key: "start_at", label: "When", render: (r) => new Date(r.start_at).toLocaleString("en-GB") },
            { key: "status", label: "Status", render: (r) => <StatusBadge status={r.status} /> },
            { key: "price_amount", label: "Price", render: (r) => `£${(r.price_amount / 100).toFixed(2)}` },
            { key: "deposit_amount", label: "Deposit", render: (r) => `£${(r.deposit_amount / 100).toFixed(2)}` },
            { key: "actions", label: "", render: (r) => (
              <span style={{ display: "flex", gap: 6 }}>
                {r.status === "temp" && (
                  <button onClick={() => setDialog({ id: r.id, action: "confirm", needReason: false })}
                    style={{ cursor: "pointer", border: "none", background: "#10b981", color: "#fff", borderRadius: 6, padding: "4px 10px" }}>Confirm</button>
                )}
                {["temp", "confirmed"].includes(r.status) && (
                  <button onClick={() => setDialog({ id: r.id, action: "cancel", needReason: true })}
                    style={{ cursor: "pointer", border: "none", background: "#ef4444", color: "#fff", borderRadius: 6, padding: "4px 10px" }}>Cancel</button>
                )}
              </span>
            )},
          ]}
          rows={rows}
        />
      )}
      {dialog && (
        <ConfirmDialog
          title={dialog.action === "cancel" ? "Cancel this appointment?" : "Confirm this appointment?"}
          requireReason={dialog.needReason}
          onConfirm={(reason) => doAction(dialog.action, reason)}
          onCancel={() => setDialog(null)}
        />
      )}
    </div>
  );
}
