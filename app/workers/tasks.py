"""Background jobs (called by scheduler or manually via API/scripts)."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.services import booking_service, clinic_service, notification_service


def job_expire_temp_bookings(db: Session) -> int:
    return booking_service.expire_stale_temp_bookings(db)


def job_send_due_reminders(db: Session, clinic_id: str) -> int:
    notes = notification_service.reminders_due(db, clinic_id)
    for n in notes:
        # actual sending goes through integrations.sms_provider in Part 4
        notification_service.mark_sent(db, n.id)
    return len(notes)


def job_retry_failed_notifications(db: Session, clinic_id: str) -> int:
    pending = notification_service.pending_outbound(db, clinic_id)
    for n in pending:
        n.attempts += 1
        if n.attempts >= 5:
            n.status = "failed"
            n.last_error = "max retries reached"
        else:
            n.status = "queued"  # real sender picks it up in Part 4
    db.commit()
    return len(pending)
