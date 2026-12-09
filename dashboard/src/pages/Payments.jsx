import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client.js";
import ConfirmDialog from "../components/ConfirmDialog.jsx";
import DataTable from "../components/DataTable.jsx";
import FilterBar from "../components/FilterBar.jsx";
import StatusBadge from "../components/StatusBadge.jsx";

const STATUS_OPTS = ["pending", "gateway_verified", "manual_verified", "rejected"];

export default function Payments() {
  const [rows, setRows] = useState([]);
  const [filters, setFilters] = useState({ status: "pending" });
  const [dialog, setDialog] = useState(null);

  const load = useCallback(() => {
    const p = new URLSearchParams();
    if (filters.status) p.set("status", filters.status);
    api.get(`/payments?${p}`).then((d) => setRows(d.items)).catch(() => {});
  }, [filters]);
  useEffect(load, [load]);

  const decide = async (approve, reason) => {
    try {
      await api.post(`/payments/${dialog.id}/decision`, { approve, reason: reason || undefined });
      setDialog(null); load();
    } catch (e) { alert(e.message); setDialog(null); }
  };

  return (
    <div>
      <h2>Payments — verify receipts</h2>
      <FilterBar filters={[{ key: "status", label: "Status", options: STATUS_OPTS }]} value={filters} onChange={setFilters} />
      <DataTable
        columns={[
          { key: "id", label: "Payment", render: (r) => r.id.slice(0, 8) },
          { key: "appointment_id", label: "Appointment", render: (r) => r.appointment_id?.slice(0, 8) },
          { key: "amount", label: "Amount", render: (r) => `£${(r.amount / 100).toFixed(2)}` },
          { key: "method", label: "Method" },
          { key: "status", label: "Status", render: (r) => <StatusBadge status={r.status} /> },
          { key: "receipt_image_url", label: "Receipt", render: (r) =>
              r.receipt_image_url ? <a href={r.receipt_image_url} target="_blank" rel="noreferrer">view 📎</a> : "—" },
          { key: "actions", label: "", render: (r) => r.status === "pending" ? (
            <span style={{ display: "flex", gap: 6 }}>
              <button onClick={() => setDialog({ id: r.id, approve: true })}
                style={{ cursor: "pointer", border: "none", background: "#10b981", color: "#fff", borderRadius: 6, padding: "4px 10px" }}>Approve</button>
              <button onClick={() => setDialog({ id: r.id, approve: false })}
                style={{ cursor: "pointer", border: "none", background: "#ef4444", color: "#fff", borderRadius: 6, padding: "4px 10px" }}>Reject</button>
            </span>
          ) : null },
        ]}
        rows={rows}
        empty="No payments in this status"
      />
      {dialog && (
        <ConfirmDialog
          title={dialog.approve ? "Approve this payment?" : "Reject this payment?"}
          requireReason={!dialog.approve}
          onConfirm={(reason) => decide(dialog.approve, reason)}
          onCancel={() => setDialog(null)}
        />
      )}
    </div>
  );
}
