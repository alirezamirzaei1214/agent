"""Feature 2: how full are the hours, specialists and rooms."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.constants import AppointmentStatus
from app.models.appointment import Appointment
from app.services import clinic_service


def occupancy(db: Session, clinic_id: str, days: int = 7) -> dict:
    """Booked slot-minutes / available slot-minutes per specialist."""
    start = datetime.now(timezone.utc) - timedelta(days=days)
    end = datetime.now(timezone.utc)
    appts = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.DONE]),
        Appointment.start_at >= start, Appointment.start_at <= end).all()

    per_specialist = {}
    for a in appts:
        row = per_specialist.setdefault(a.specialist_id or "unassigned",
                                        {"minutes": 0, "bookings": 0})
        row["minutes"] += a.duration_minutes
        row["bookings"] += 1

    # rough available capacity: schedules x days (not perfect; good enough for trend)
    schedules = clinic_service.list_schedules(db, clinic_id)
    daily_minutes = sum(
        (s.end_time.hour * 60 + s.end_time.minute) - (s.start_time.hour * 60 + s.start_time.minute)
        for s in schedules)

    out = []
    for sid, row in per_specialist.items():
        available = daily_minutes * days
        out.append({
            "specialist_id": sid,
            "bookings": row["bookings"],
            "booked_minutes": row["minutes"],
            "available_minutes": available,
            "occupancy_pct": round(row["minutes"] / available * 100, 1) if available else None,
        })
    out.sort(key=lambda x: -(x["occupancy_pct"] or 0))
    return {"period_days": days, "specialists": out}
