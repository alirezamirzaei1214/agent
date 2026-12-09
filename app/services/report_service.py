"""Daily operational reports: today's bookings, unpaid deposits, unanswered handoffs."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.constants import AppointmentStatus, PaymentStatus
from app.models.appointment import Appointment
from app.models.payment import Payment
from app.models.conversation import HandoffTicket


def today_snapshot(db: Session, clinic_id: str) -> dict:
    now = datetime.now(timezone.utc)
    day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end = day_start + timedelta(days=1)

    todays = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.start_at >= day_start,
        Appointment.start_at < day_end,
        Appointment.status.in_([AppointmentStatus.CONFIRMED, AppointmentStatus.TEMP]),
    ).order_by(Appointment.start_at).all()

    unpaid = db.query(Payment).filter(
        Payment.clinic_id == clinic_id,
        Payment.status == PaymentStatus.PENDING,
    ).all()

    open_tickets = db.query(HandoffTicket).filter(
        HandoffTicket.clinic_id == clinic_id,
        HandoffTicket.status == "open",
    ).count()

    temp_expiring = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.status == AppointmentStatus.TEMP,
        Appointment.expires_at != None,  # noqa: E711
    ).count()

    return {
        "date": now.date().isoformat(),
        "appointments_today": len(todays),
        "appointments": [
            {"id": a.id, "time": a.start_at.isoformat(), "status": a.status,
             "customer_id": a.customer_id, "service_id": a.service_id}
            for a in todays
        ],
        "pending_payments": len(unpaid),
        "open_handoffs": open_tickets,
        "temp_bookings_unpaid": temp_expiring,
    }


def weekly_summary(db: Session, clinic_id: str) -> dict:
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)
    created = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.created_at >= week_ago).count()
    cancelled = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.status == AppointmentStatus.CANCELLED,
        Appointment.updated_at >= week_ago).count()
    confirmed = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.status == AppointmentStatus.CONFIRMED,
        Appointment.created_at >= week_ago).count()
    return {"days": 7, "created": created, "confirmed": confirmed,
            "cancelled": cancelled,
            "cancel_rate": round(cancelled / created, 3) if created else None}
