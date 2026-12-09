import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client.js";
import DataTable from "../components/DataTable.jsx";

export default function Catalog() {
  const [services, setServices] = useState([]);
  const [specialists, setSpecialists] = useState([]);
  const [form, setForm] = useState({ name: "", category: "", duration_minutes: 30, deposit_amount: 0 });
  const [msg, setMsg] = useState("");

  const load = useCallback(() => {
    api.get("/clinic/services").then(setServices).catch(() => {});
    api.get("/clinic/specialists").then(setSpecialists).catch(() => {});
  }, []);
  useEffect(load, [load]);

  const addService = async (e) => {
    e.preventDefault(); setMsg("");
    try {
      const d = await api.post("/clinic/services", { ...form, duration_minutes: Number(form.duration_minutes), deposit_amount: Number(form.deposit_amount) });
      await api.post(`/clinic/services/${d.id}/price`, { amount: Number(form.deposit_amount) || 5000 });
      setForm({ name: "", category: "", duration_minutes: 30, deposit_amount: 0 }); load();
    } catch (err) { setMsg(err.message); }
  };

  const setPrice = async (svc) => {
    const amount = prompt(`New price for "${svc.name}" in pence (e.g. 60000 = £600):`);
    if (!amount) return;
    try { await api.post(`/clinic/services/${svc.id}/price`, { amount: Number(amount) }); load(); }
    catch (e) { alert(e.message); }
  };

  return (
    <div>
      <h2>Catalog — services & specialists</h2>
      <form onSubmit={addService} style={{ display: "flex", gap: 8, marginBottom: 16, flexWrap: "wrap" }}>
        <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })}
          placeholder="Service name" required style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd" }} />
        <input value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}
          placeholder="Category" style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd" }} />
        <input value={form.duration_minutes} onChange={(e) => setForm({ ...form, duration_minutes: e.target.value })}
          type="number" min="5" placeholder="Minutes" style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd", width: 90 }} />
        <button style={{ padding: "8px 16px", borderRadius: 8, border: "none", background: "#7c3aed", color: "#fff", cursor: "pointer" }}>Add service</button>
        {msg && <span style={{ color: "#ef4444", fontSize: 13, alignSelf: "center" }}>{msg}</span>}
      </form>
      <DataTable
        columns={[
          { key: "name", label: "Service" },
          { key: "category", label: "Category" },
          { key: "duration_minutes", label: "Minutes" },
          { key: "is_active", label: "Active", render: (r) => r.is_active ? "✅" : "—" },
          { key: "price", label: "", render: (r) => (
            <button onClick={() => setPrice(r)} style={{ cursor: "pointer", border: "1px solid #ddd",
              background: "#fff", borderRadius: 6, padding: "4px 10px" }}>Set price</button>
          )},
        ]}
        rows={services} empty="No services"
      />
      <h3 style={{ fontSize: 15, marginTop: 24 }}>Specialists</h3>
      <DataTable
        columns={[{ key: "full_name", label: "Name" }, { key: "title", label: "Title" }]}
        rows={specialists} empty="No specialists"
      />
    </div>
  );
}
