export default function ChatViewer({ messages }) {
  if (!messages?.length) return <p style={{ color: "#888", fontSize: 13 }}>No messages.</p>;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
      {messages.map((m, i) => (
        <div key={i} style={{
          alignSelf: m.direction === "in" ? "flex-start" : "flex-end",
          maxWidth: "75%", padding: "8px 12px", borderRadius: 12, fontSize: 13,
          background: m.direction === "in" ? "#fff" : "#7c3aed", color: m.direction === "in" ? "#111" : "#fff",
          border: m.direction === "in" ? "1px solid #eee" : "none",
          whiteSpace: "pre-wrap",
        }}>
          <div style={{ fontSize: 10, opacity: 0.7, marginBottom: 2 }}>
            {m.sender} · {new Date(m.created_at).toLocaleString()}
          </div>
          {m.body}
        </div>
      ))}
    </div>
  );
}
