export default function CalendarView({ appointments }) {
  const byDay = {};
  for (const a of appointments) {
    const day = new Date(a.start_at).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" });
    (byDay[day] = byDay[day] || []).push(a);
  }
  return (
    <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(220px,1fr))", gap: 12 }}>
      {Object.entries(byDay).map(([day, items]) => (
        <div key={day} style={{ background: "#fff", borderRadius: 10, padding: 12 }}>
          <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 8, color: "#4c1d95" }}>{day}</div>
          {items.map((a) => (
            <div key={a.id} style={{ fontSize: 13, padding: "6px 0", borderTop: "1px solid #f0f0f0" }}>
              🕐 {new Date(a.start_at).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })}
              {" "}— {a.status}
            </div>
          ))}
        </div>
      ))}
      {!appointments.length && <p style={{ color: "#888" }}>No appointments in range.</p>}
    </div>
  );
}
