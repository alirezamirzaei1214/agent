"""Period comparison and per-channel performance."""
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.growth.base import period_range
from app.growth.performance.metrics import compute


def compare_periods(db: Session, clinic_id: str, days: int = 30) -> dict:
    end = datetime.now(timezone.utc)
    mid = end - timedelta(days=days // 2)
    start = end - timedelta(days=days)
    current = compute(db, clinic_id, mid, end)
    previous = compute(db, clinic_id, start, mid)
    delta = {}
    for k in ("bookings", "confirmed", "revenue"):
        cur, prev = current[k], previous[k]
        delta[k] = ({"current": cur, "previous": prev,
                     "change_pct": round((cur - prev) / prev * 100, 1) if prev else None})
    return {"current": current, "previous": previous, "delta": delta}


from datetime import datetime, timedelta, timezone  # noqa: E402


def by_channel(db: Session, clinic_id: str, start: datetime, end: datetime) -> dict:
    from app.models.appointment import Appointment
    rows = db.query(Appointment.source_channel, func.count()).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.created_at >= start,
        Appointment.created_at <= end,
    ).group_by(Appointment.source_channel).all()
    return {ch or "unknown": cnt for ch, cnt in rows}
