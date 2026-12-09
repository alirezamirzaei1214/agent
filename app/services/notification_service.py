"""Notifications: confirmations, reminders, staff alerts.

Rule: sent ONLY after a successful booking state change, and never twice
for the same event (dedup_key).
"""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.constants import AppointmentStatus
from app.core.timeutils import clinic_now, jalali_str
from app.models.appointment import Appointment
from app.models.notification import NotificationLog


TEMPLATES = {
    "confirm": "Your appointment at {clinic} on {when} is confirmed. Reference: {ref}",
    "reminder": "Reminder: you have an appointment at {clinic} on {when}. Reference: {ref}",
    "cancel": "Your appointment on {when} has been cancelled. Reference: {ref}",
    "reschedule": "Your appointment has been moved to {when}. Reference: {ref}",
    "staff_alert": "New {kind} (ref {ref}) needs attention: {detail}",
}


def _log(db: Session, clinic_id: str, customer_id: str | None, appointment_id: str | None,
         channel: str, kind: str, body: str, dedup_key: str | None = None) -> NotificationLog:
    if dedup_key:
        existing = db.query(NotificationLog).filter_by(clinic_id=clinic_id,
                                                       dedup_key=dedup_key).first()
        if existing:
            return existing  # never send the same notification twice
    n = NotificationLog(clinic_id=clinic_id, customer_id=customer_id,
                        appointment_id=appointment_id, channel=channel, kind=kind,
                        body=body, status="queued", dedup_key=dedup_key)
    db.add(n)
    db.commit()
    db.refresh(n)
    return n


def _fmt(db: Session, clinic_id: str, clinic_name: str, a: Appointment, kind: str) -> str:
    when = a.start_at.strftime("%A %d %B %Y at %H:%M") + " (clinic local time)"
    return TEMPLATES[kind].format(clinic=clinic_name, when=when, ref=a.id[:8])


def notify_confirmation(db: Session, clinic_id: str, clinic_name: str,
                        a: Appointment, channel: str = "sms") -> NotificationLog | None:
    if a.status != AppointmentStatus.CONFIRMED:
        return None
    return _log(db, clinic_id, a.customer_id, a.id, channel, "confirm",
                _fmt(db, clinic_id, clinic_name, a, "confirm"),
                dedup_key=f"confirm:{a.id}")


def notify_cancellation(db: Session, clinic_id: str, clinic_name: str,
                        a: Appointment, channel: str = "sms") -> NotificationLog | None:
    return _log(db, clinic_id, a.customer_id, a.id, channel, "cancel",
                _fmt(db, clinic_id, clinic_name, a, "cancel"),
                dedup_key=f"cancel:{a.id}:{a.updated_at}")


def notify_reschedule(db: Session, clinic_id: str, clinic_name: str,
                      a: Appointment, channel: str = "sms") -> NotificationLog | None:
    return _log(db, clinic_id, a.customer_id, a.id, channel, "reschedule",
                _fmt(db, clinic_id, clinic_name, a, "reschedule"),
                dedup_key=f"resched:{a.id}:{a.updated_at}")


def notify_staff(db: Session, clinic_id: str, kind: str, detail: str,
                 ref: str | None = None, channel: str = "telegram") -> NotificationLog:
    body = TEMPLATES["staff_alert"].format(kind=kind, ref=ref or "-", detail=detail)
    return _log(db, clinic_id, None, None, channel, f"staff_{kind}", body,
                dedup_key=f"staff:{kind}:{ref}:{detail[:40]}")


def reminders_due(db: Session, clinic_id: str, hours_ahead: int = 24) -> list[NotificationLog]:
    """Confirmated appointments starting within the window that have no reminder yet."""
    now = datetime.now(timezone.utc)
    window_end = now + timedelta(hours=hours_ahead)
    appts = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.status == AppointmentStatus.CONFIRMED,
        Appointment.start_at > now,
        Appointment.start_at <= window_end,
    ).all()
    out = []
    for a in appts:
        already = db.query(NotificationLog).filter_by(
            clinic_id=clinic_id, appointment_id=a.id, kind="reminder").first()
        if already:
            continue
        out.append(_log(db, clinic_id, a.customer_id, a.id, "sms", "reminder",
                        _fmt(db, clinic_id, "", a, "reminder"), dedup_key=f"reminder:{a.id}"))
    return out


def mark_sent(db: Session, notification_id: str) -> None:
    n = db.get(NotificationLog, notification_id)
    if n:
        n.status = "sent"
        n.attempts += 1
        db.commit()


def mark_failed(db: Session, notification_id: str, error: str) -> None:
    n = db.get(NotificationLog, notification_id)
    if n:
        n.status = "failed"
        n.attempts += 1
        n.last_error = error[:250]
        db.commit()


def pending_outbound(db: Session, clinic_id: str, limit: int = 50) -> list[NotificationLog]:
    return db.query(NotificationLog).filter_by(
        clinic_id=clinic_id, status="queued").limit(limit).all()
