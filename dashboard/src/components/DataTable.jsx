export default function DataTable({ columns, rows, empty = "No records" }) {
  return (
    <table style={{ width: "100%", borderCollapse: "collapse", background: "#fff",
                    borderRadius: 10, overflow: "hidden", fontSize: 14 }}>
      <thead>
        <tr style={{ background: "#efeafd", textAlign: "left" }}>
          {columns.map((c) => (
            <th key={c.key} style={{ padding: "10px 12px", color: "#4c1d95" }}>{c.label}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.length === 0 && (
          <tr><td colSpan={columns.length} style={{ padding: 20, color: "#888", textAlign: "center" }}>{empty}</td></tr>
        )}
        {rows.map((r, i) => (
          <tr key={i} style={{ borderTop: "1px solid #eee" }}>
            {columns.map((c) => (
              <td key={c.key} style={{ padding: "10px 12px" }}>{c.render ? c.render(r) : r[c.key]}</td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
