import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client.js";
import DataTable from "../components/DataTable.jsx";

export default function Customers() {
  const [rows, setRows] = useState([]);
  const [q, setQ] = useState("");
  const [form, setForm] = useState({ full_name: "", phone: "" });
  const [msg, setMsg] = useState("");

  const load = useCallback(() => {
    const p = new URLSearchParams();
    if (q) p.set("q", q);
    api.get(`/customers?${p}`).then((d) => setRows(d.items)).catch(() => {});
  }, [q]);
  useEffect(load, [load]);

  const add = async (e) => {
    e.preventDefault();
    setMsg("");
    try { await api.post("/customers", form); setForm({ full_name: "", phone: "" }); load(); }
    catch (err) { setMsg(err.message); }
  };

  return (
    <div>
      <h2>Customers</h2>
      <div style={{ display: "flex", gap: 8, marginBottom: 14 }}>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search name or phone…"
          style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd", width: 260 }} />
      </div>
      <form onSubmit={add} style={{ display: "flex", gap: 8, marginBottom: 16 }}>
        <input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })}
          placeholder="Full name" required
          style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd" }} />
        <input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })}
          placeholder="Phone (+44…)" required
          style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd" }} />
        <button style={{ padding: "8px 16px", borderRadius: 8, border: "none",
                         background: "#7c3aed", color: "#fff", cursor: "pointer" }}>Add</button>
        {msg && <span style={{ color: "#ef4444", fontSize: 13, alignSelf: "center" }}>{msg}</span>}
      </form>
      <DataTable
        columns={[
          { key: "full_name", label: "Name" },
          { key: "phone", label: "Phone" },
          { key: "communication_consent", label: "Consent", render: (r) => r.communication_consent ? "✅" : "—" },
        ]}
        rows={rows} empty="No customers"
      />
    </div>
  );
}
