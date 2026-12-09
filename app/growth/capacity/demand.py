"""Feature 2: quiet hours and quiet days — where demand is thin."""
from datetime import datetime, timedelta, timezone

from collections import Counter

from sqlalchemy.orm import Session

from app.models.appointment import Appointment


def quiet_times(db: Session, clinic_id: str, days: int = 30) -> dict:
    start = datetime.now(timezone.utc) - timedelta(days=days)
    rows = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.start_at >= start,
        Appointment.status.in_(["confirmed", "done"])).all()
    by_hour = Counter(a.start_at.hour for a in rows)
    by_weekday = Counter(a.start_at.weekday() for a in rows)
    quiet_hours = sorted(by_hour, key=lambda h: by_hour[h])[:3]
    quiet_days = sorted(by_weekday, key=lambda d: by_weekday[d])[:2]
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    return {"period_days": days, "busiest_hours": sorted(by_hour, key=lambda h: -by_hour[h])[:3],
            "quiet_hours": quiet_hours,
            "quiet_days": [day_names[d] for d in quiet_days],
            "hour_counts": {str(h): c for h, c in sorted(by_hour.items())}}
