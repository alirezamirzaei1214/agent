"""Feature 2: when a booking is cancelled, offer the slot to the waitlist."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.appointment import Appointment, WaitlistEntry
from app.services import notification_service


def match_cancelled_slot(db: Session, clinic_id: str, appointment: Appointment) -> list[dict]:
    """Called after a cancellation: notify the best-fitting waitlist entries."""
    entries = db.query(WaitlistEntry).filter_by(clinic_id=clinic_id, status="waiting").all()
    notified = []
    for w in entries:
        if w.service_id and appointment.service_id != w.service_id:
            continue
        if w.specialist_id and appointment.specialist_id != w.specialist_id:
            continue
        start = appointment.start_at.replace(tzinfo=timezone.utc)
        if w.preferred_from and start < w.preferred_from.replace(tzinfo=timezone.utc):
            continue
        if w.preferred_to and start > w.preferred_to.replace(tzinfo=timezone.utc):
            continue
        notification_service.notify_staff(
            db, clinic_id, "waitlist_match",
            f"A cancelled slot at {start.isoformat()} matches this waitlist entry",
            ref=w.id)
        w.status = "notified"
        notified.append({"waitlist_id": w.id, "customer_id": w.customer_id})
    if notified:
        db.commit()
    return notified
