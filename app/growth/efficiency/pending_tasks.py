"""Feature 6: what is still waiting for a human — stuck processes."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.appointment import Appointment
from app.models.conversation import HandoffTicket
from app.models.notification import NotificationLog
from app.models.payment import Payment


def pending(db: Session, clinic_id: str) -> dict:
    now = datetime.now(timezone.utc)
    stale_cutoff = now - timedelta(hours=24)
    unpaid_temp = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.status == "temp",
        Appointment.expires_at != None,  # noqa: E711
        Appointment.expires_at < now + timedelta(hours=2)).count()
    open_handoffs = db.query(HandoffTicket).filter(
        HandoffTicket.clinic_id == clinic_id,
        HandoffTicket.status.in_(["open", "in_progress"])).count()
    stale_handoffs = db.query(HandoffTicket).filter(
        HandoffTicket.clinic_id == clinic_id,
        HandoffTicket.status.in_(["open", "in_progress"]),
        HandoffTicket.created_at < stale_cutoff).count()
    pending_payments = db.query(Payment).filter(
        Payment.clinic_id == clinic_id,
        Payment.status == "pending").count()
    failed_notifications = db.query(NotificationLog).filter(
        NotificationLog.clinic_id == clinic_id,
        NotificationLog.status == "failed").count()
    return {"unpaid_temp_bookings": unpaid_temp,
            "open_handoffs": open_handoffs,
            "handoffs_older_than_24h": stale_handoffs,
            "payments_awaiting_verification": pending_payments,
            "failed_notifications": failed_notifications}
