"""Feature 3: did the customer come back after the campaign?"""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.growth.models import Campaign
from app.models.appointment import Appointment


def measure(db: Session, clinic_id: str, campaign_id: str, window_days: int = 30) -> dict:
    c = db.get(Campaign, campaign_id)
    if not c or c.clinic_id != clinic_id:
        return {"error": "campaign not found"}
    if c.status != "sent":
        return {"returned": 0, "message": "campaign not sent yet"}
    start = c.created_at.replace(tzinfo=timezone.utc)
    end = start + timedelta(days=window_days)
    returned = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.created_at >= start,
        Appointment.created_at <= end,
        Appointment.status.in_(["confirmed", "done"])).count()
    c.returned_count = returned
    db.commit()
    rate = round(returned / c.sent_count * 100, 1) if c.sent_count else None
    return {"campaign": c.name, "sent": c.sent_count, "returned_bookings": returned,
            "return_rate_pct": rate}
