export default function FilterBar({ filters, value, onChange }) {
  return (
    <div style={{ display: "flex", gap: 8, marginBottom: 14, flexWrap: "wrap" }}>
      {filters.map((f) => (
        <select key={f.key} value={value[f.key] ?? ""} onChange={(e) => onChange({ ...value, [f.key]: e.target.value })}
          style={{ padding: "7px 10px", borderRadius: 8, border: "1px solid #ddd", fontSize: 13, background: "#fff" }}>
          <option value="">{f.label}: all</option>
          {f.options.map((o) => (
            <option key={o.value ?? o} value={o.value ?? o}>{o.label ?? o}</option>
          ))}
        </select>
      ))}
    </div>
  );
}
