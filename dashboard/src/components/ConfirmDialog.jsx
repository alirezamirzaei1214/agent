import { useState } from "react";

export default function ConfirmDialog({ title, requireReason = false, onConfirm, onCancel }) {
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  return (
    <div style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,.4)",
                  display: "flex", alignItems: "center", justifyContent: "center", zIndex: 1000 }}>
      <div style={{ background: "#fff", borderRadius: 12, padding: 24, width: 380 }}>
        <h3 style={{ margin: "0 0 12px" }}>{title}</h3>
        {requireReason && (
          <textarea
            placeholder="Reason (required) — stored in the audit log"
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            style={{ width: "100%", minHeight: 70, border: "1px solid #ddd",
                     borderRadius: 8, padding: 10, fontSize: 13, boxSizing: "border-box" }}
          />
        )}
        <div style={{ display: "flex", gap: 8, marginTop: 16, justifyContent: "flex-end" }}>
          <button onClick={onCancel} style={{ padding: "8px 14px", borderRadius: 8,
                    border: "1px solid #ccc", background: "#fff", cursor: "pointer" }}>Cancel</button>
          <button
            disabled={busy || (requireReason && reason.trim().length < 3)}
            onClick={async () => { setBusy(true); await onConfirm(reason); setBusy(false); }}
            style={{ padding: "8px 14px", borderRadius: 8, border: "none",
                     background: "#7c3aed", color: "#fff", cursor: "pointer",
                     opacity: busy || (requireReason && reason.trim().length < 3) ? 0.5 : 1 }}>
            Confirm
          </button>
        </div>
      </div>
    </div>
  );
}
