import { useCallback, useEffect, useState } from "react";
import { api } from "../api/client.js";
import ChatViewer from "../components/ChatViewer.jsx";
import DataTable from "../components/DataTable.jsx";
import StatusBadge from "../components/StatusBadge.jsx";

export default function Conversations() {
  const [list, setList] = useState([]);
  const [openId, setOpenId] = useState(null);
  const [detail, setDetail] = useState(null);
  const [handoffs, setHandoffs] = useState([]);

  const load = useCallback(() => {
    api.get("/conversations").then((d) => setList(d.items)).catch(() => {});
    api.get("/conversations/handoffs/list").then((d) => setHandoffs(d.items)).catch(() => {});
  }, []);
  useEffect(load, [load]);

  const open = async (id) => {
    setOpenId(id);
    setDetail(await api.get(`/conversations/${id}`));
  };

  const resolve = async (id) => {
    const note = prompt("Resolution note (required):");
    if (!note) return;
    try { await api.post(`/conversations/handoffs/${id}/resolve`, { status: "resolved", note }); load(); }
    catch (e) { alert(e.message); }
  };

  return (
    <div>
      <h2>Conversations</h2>
      <div style={{ display: "flex", gap: 20, alignItems: "flex-start" }}>
        <div style={{ flex: 1 }}>
          <DataTable
            columns={[
              { key: "channel", label: "Channel" },
              { key: "status", label: "Status", render: (r) => <StatusBadge status={r.status} /> },
              { key: "intent", label: "Last intent" },
              { key: "open", label: "", render: (r) => (
                <button onClick={() => open(r.id)} style={{ cursor: "pointer", border: "none",
                  background: "#7c3aed", color: "#fff", borderRadius: 6, padding: "4px 10px" }}>View</button>
              )},
            ]}
            rows={list} empty="No conversations yet"
          />
          <h3 style={{ fontSize: 15, marginTop: 24 }}>Human handoffs</h3>
          <DataTable
            columns={[
              { key: "reason", label: "Reason" },
              { key: "summary", label: "Summary", render: (r) => (r.summary || "").slice(0, 60) },
              { key: "status", label: "Status", render: (r) => <StatusBadge status={r.status} /> },
              { key: "resolve", label: "", render: (r) => r.status !== "resolved" ? (
                <button onClick={() => resolve(r.id)} style={{ cursor: "pointer", border: "none",
                  background: "#10b981", color: "#fff", borderRadius: 6, padding: "4px 10px" }}>Resolve</button>
              ) : null },
            ]}
            rows={handoffs} empty="No handoff tickets"
          />
        </div>
        {openId && (
          <div style={{ width: 340, background: "#fff", borderRadius: 10, padding: 14 }}>
            <h4 style={{ margin: "0 0 10px" }}>Conversation {openId.slice(0, 8)}</h4>
            <ChatViewer messages={detail?.messages} />
          </div>
        )}
      </div>
    </div>
  );
}
