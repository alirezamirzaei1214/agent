"""Feature 3: loyal / frequent / at-risk segmentation."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.constants import AppointmentStatus
from app.models.appointment import Appointment
from app.models.customer import Customer


def segment(db: Session, clinic_id: str, at_risk_days: int = 60) -> dict:
    now = datetime.now(timezone.utc)
    customers = db.query(Customer).filter_by(clinic_id=clinic_id).all()
    out = {"loyal": [], "regular": [], "at_risk": [], "one_time": []}
    for c in customers:
        appts = db.query(Appointment).filter(
            Appointment.clinic_id == clinic_id,
            Appointment.customer_id == c.id,
            Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.DONE]),
        ).order_by(Appointment.start_at).all()
        if not appts:
            continue
        count = len(appts)
        last = appts[-1].start_at.replace(tzinfo=timezone.utc)
        days_since = (now - last).days
        entry = {"customer_id": c.id, "name": c.full_name,
                 "bookings": count, "days_since_last": days_since}
        if count >= 5 and days_since <= at_risk_days:
            out["loyal"].append(entry)
        elif count >= 2:
            if days_since > at_risk_days:
                out["at_risk"].append(entry)
            else:
                out["regular"].append(entry)
        elif days_since > at_risk_days:
            out["one_time"].append(entry)
        else:
            out["regular"].append(entry)
    for k in out:
        out[k] = sorted(out[k], key=lambda x: -x["bookings"])[:20]
    return out
