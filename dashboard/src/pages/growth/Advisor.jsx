import { useState } from "react";
import { api } from "../../api/client.js";

const SUGGESTIONS = ["Which services are trending?", "Which channel brings most bookings?",
                    "Which leads should I follow up?", "When are our quiet hours?"];

export default function Advisor() {
  const [q, setQ] = useState("");
  const [result, setResult] = useState(null);
  const [weekly, setWeekly] = useState(null);
  const [busy, setBusy] = useState(false);

  const ask = async (question) => {
    setBusy(true); setResult(null);
    try {
      const p = new URLSearchParams({ q: question });
      setResult(await api.get(`/growth/advisor/ask?${p}`));
    } catch (e) { setResult({ answer: e.message, confidence: "none" }); }
    setBusy(false);
  };
  const weeklyReport = async () => {
    setBusy(true);
    try { setWeekly(await api.post("/growth/advisor/weekly")); }
    catch (e) { alert(e.message); }
    setBusy(false);
  };

  return (
    <div>
      <h2>Advisor — ask about your clinic</h2>
      <div style={{ display: "flex", gap: 8, marginBottom: 14 }}>
        <input value={q} onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && q.trim() && ask(q)}
          placeholder="e.g. which services are trending?"
          style={{ flex: 1, padding: "10px 12px", borderRadius: 8, border: "1px solid #ddd" }} />
        <button disabled={busy || !q.trim()} onClick={() => ask(q)}
          style={{ padding: "10px 18px", borderRadius: 8, border: "none",
                   background: "#7c3aed", color: "#fff", cursor: "pointer" }}>Ask</button>
      </div>
      <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginBottom: 18 }}>
        {SUGGESTIONS.map((s) => (
          <button key={s} onClick={() => ask(s)} style={{ fontSize: 12, padding: "5px 10px",
            borderRadius: 999, border: "1px solid #ddd", background: "#fff", cursor: "pointer", color: "#555" }}>
            {s}
          </button>
        ))}
      </div>
      {result && (
        <div style={{ background: "#fff", borderRadius: 10, padding: 16, marginBottom: 16 }}>
          <p style={{ margin: 0, fontSize: 14 }}>{result.answer}</p>
          <div style={{ marginTop: 10, fontSize: 12, color: "#777" }}>
            Confidence: <b>{result.confidence}</b>{result.evidence && <> · Evidence: {result.evidence}</>}
          </div>
          {result.disclaimer && <p style={{ fontSize: 12, color: "#9a3412", marginTop: 6 }}>{result.disclaimer}</p>}
        </div>
      )}
      <button onClick={weeklyReport} disabled={busy} style={{ padding: "9px 16px",
        borderRadius: 8, border: "1px solid #ddd", background: "#fff", cursor: "pointer" }}>
        📋 Build weekly report (top 3 opportunities)
      </button>
      {weekly && (
        <div style={{ background: "#fff", borderRadius: 10, padding: 16, marginTop: 14 }}>
          <h3 style={{ fontSize: 15, margin: "0 0 8px" }}>Week of {weekly.week_of}</h3>
          <p style={{ fontSize: 13, color: "#555", margin: "0 0 10px" }}>
            {weekly.bookings} bookings · £{((weekly.revenue || 0) / 100).toFixed(2)} verified revenue
          </p>
          {(weekly.opportunities || []).map((o, i) => (
            <div key={i} style={{ borderTop: "1px solid #eee", padding: "10px 0" }}>
              <b style={{ fontSize: 14 }}>{o.title}</b>
              <div style={{ fontSize: 13, color: "#666" }}>{o.why} · confidence: {o.confidence}</div>
            </div>
          ))}
          <p style={{ fontSize: 12, color: "#888", marginTop: 8 }}>{weekly.honesty_note}</p>
        </div>
      )}
    </div>
  );
}
