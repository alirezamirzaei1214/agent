import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client.js";
import DataTable from "../components/DataTable.jsx";

export default function Knowledge() {
  const [rows, setRows] = useState([]);
  const [form, setForm] = useState({ question: "", answer: "", category: "", keywords: "" });

  const load = useCallback(() => {
    api.get("/knowledge").then(setRows).catch(() => {});
  }, []);
  useEffect(load, [load]);

  const add = async (e) => {
    e.preventDefault();
    try { await api.post("/knowledge", form); setForm({ question: "", answer: "", category: "", keywords: "" }); load(); }
    catch (err) { alert(err.message); }
  };
  const remove = async (id) => {
    if (!confirm("Delete this entry? The agent will no longer use it.")) return;
    try { await api.del(`/knowledge/${id}`); load(); } catch (e) { alert(e.message); }
  };

  return (
    <div>
      <h2>Knowledge — verified FAQ (the agent's only answer source)</h2>
      <form onSubmit={add} style={{ display: "grid", gridTemplateColumns: "1fr 2fr 1fr 1fr auto", gap: 8, marginBottom: 16 }}>
        <input value={form.question} onChange={(e) => setForm({ ...form, question: e.target.value })}
          placeholder="Question" required style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd" }} />
        <input value={form.answer} onChange={(e) => setForm({ ...form, answer: e.target.value })}
          placeholder="Verified answer" required style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd" }} />
        <input value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}
          placeholder="Category" style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd" }} />
        <input value={form.keywords} onChange={(e) => setForm({ ...form, keywords: e.target.value })}
          placeholder="Keywords" style={{ padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd" }} />
        <button style={{ padding: "8px 16px", borderRadius: 8, border: "none", background: "#7c3aed", color: "#fff", cursor: "pointer" }}>Add</button>
      </form>
      <DataTable
        columns={[
          { key: "question", label: "Question" },
          { key: "answer", label: "Answer", render: (r) => (r.answer || "").slice(0, 80) },
          { key: "category", label: "Category" },
          { key: "del", label: "", render: (r) => (
            <button onClick={() => remove(r.id)} style={{ cursor: "pointer", border: "none",
              background: "#ef4444", color: "#fff", borderRadius: 6, padding: "4px 10px" }}>Delete</button>
          )},
        ]}
        rows={rows} empty="No FAQ entries — the agent will escalate questions instead"
      />
    </div>
  );
}
