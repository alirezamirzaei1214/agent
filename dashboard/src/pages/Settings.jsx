import { useEffect, useState } from "react";
import { api } from "../api/client.js";

export default function Settings() {
  const [clinic, setClinic] = useState(null);
  const [policy, setPolicy] = useState(null);
  const [channels, setChannels] = useState(null);
  const [snippet, setSnippet] = useState("");
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    api.get("/clinic").then(setClinic).catch(() => {});
    api.get("/clinic/policy").then(setPolicy).catch(() => {});
    api.get("/channels/status").then(setChannels).catch(() => {});
    api.get("/channels/widget-snippet").then((d) => setSnippet(d.snippet)).catch(() => {});
  }, []);

  const save = async () => {
    try {
      await api.put("/clinic", { name: clinic.name, phone: clinic.phone, address: clinic.address });
      await api.put("/clinic/policy", policy);
      setSaved(true); setTimeout(() => setSaved(false), 2500);
    } catch (e) { alert(e.message); }
  };

  if (!clinic || !policy) return <p>Loading…</p>;
  const field = { padding: "8px 12px", borderRadius: 8, border: "1px solid #ddd", width: "100%", boxSizing: "border-box" };
  return (
    <div style={{ maxWidth: 620 }}>
      <h2>Settings</h2>
      <h3 style={{ fontSize: 15 }}>Clinic</h3>
      <div style={{ display: "grid", gap: 8, marginBottom: 20 }}>
        <input value={clinic.name || ""} onChange={(e) => setClinic({ ...clinic, name: e.target.value })} placeholder="Clinic name" style={field} />
        <input value={clinic.phone || ""} onChange={(e) => setClinic({ ...clinic, phone: e.target.value })} placeholder="Phone" style={field} />
        <input value={clinic.address || ""} onChange={(e) => setClinic({ ...clinic, address: e.target.value })} placeholder="Address" style={field} />
      </div>
      <h3 style={{ fontSize: 15 }}>Booking policy</h3>
      <div style={{ display: "grid", gap: 8, marginBottom: 20 }}>
        <label style={{ fontSize: 13, color: "#555" }}>Free cancellation until (hours before)</label>
        <input type="number" value={policy.cancel_free_until_hours} onChange={(e) => setPolicy({ ...policy, cancel_free_until_hours: Number(e.target.value) })} style={field} />
        <label style={{ fontSize: 13, color: "#555" }}>Cancellation penalty (%)</label>
        <input type="number" value={policy.cancel_penalty_percent} onChange={(e) => setPolicy({ ...policy, cancel_penalty_percent: Number(e.target.value) })} style={field} />
        <label style={{ fontSize: 13, color: "#555" }}>Reschedule until (hours before)</label>
        <input type="number" value={policy.reschedule_until_hours} onChange={(e) => setPolicy({ ...policy, reschedule_until_hours: Number(e.target.value) })} style={field} />
        <label style={{ fontSize: 13, color: "#555" }}>Default deposit (pence)</label>
        <input type="number" value={policy.deposit_default_amount} onChange={(e) => setPolicy({ ...policy, deposit_default_amount: Number(e.target.value) })} style={field} />
        <textarea value={policy.rules_text || ""} onChange={(e) => setPolicy({ ...policy, rules_text: e.target.value })}
          placeholder="Policy text the agent quotes verbatim" style={{ ...field, minHeight: 70 }} />
      </div>
      <button onClick={save} style={{ padding: "10px 20px", borderRadius: 8, border: "none", background: "#7c3aed", color: "#fff", cursor: "pointer" }}>
        Save settings
      </button>
      {saved && <span style={{ color: "#10b981", marginLeft: 10, fontSize: 13 }}>Saved ✓</span>}

      <h3 style={{ fontSize: 15, marginTop: 28 }}>Channels</h3>
      {channels && Object.entries(channels).map(([ch, st]) => (
        <div key={ch} style={{ display: "flex", justifyContent: "space-between", padding: "8px 0", fontSize: 14 }}>
          <span>{ch}</span>
          <span style={{ color: st.mode === "live" ? "#10b981" : "#f59e0b" }}>{st.mode}</span>
        </div>
      ))}
      <h3 style={{ fontSize: 15, marginTop: 20 }}>Website chat widget</h3>
      <p style={{ fontSize: 13, color: "#777" }}>Paste this into the clinic website before &lt;/body&gt;:</p>
      <textarea readOnly value={snippet} style={{ ...field, minHeight: 60, fontFamily: "monospace", fontSize: 12 }} />
    </div>
  );
}
