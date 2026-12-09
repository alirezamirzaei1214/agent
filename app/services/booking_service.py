"""Booking rules: temp booking with expiry, final confirm, cancel, reschedule, waitlist.

Rules enforced here (not in the agent, not in the API):
- A slot is re-checked at creation time -> no double booking.
- Temp bookings expire (scheduler frees them).
- Final confirmation ONLY when deposit policy is satisfied.
- Notifications are sent ONLY after a successful state change.
"""
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.constants import AppointmentStatus
from app.core.errors import NotFound, SlotUnavailable, ValidationFailed
from app.models.appointment import Appointment, WaitlistEntry
from app.models.service import Service
from app.services import calendar_service, clinic_service, customer_service


def _aware(dt: datetime | None) -> datetime | None:
    """SQLite returns naive datetimes; treat them as UTC."""
    if dt is None:
        return None
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


def _get_appointment(db: Session, clinic_id: str, appointment_id: str) -> Appointment:
    a = db.get(Appointment, appointment_id)
    if not a or a.clinic_id != clinic_id:
        raise NotFound("Appointment")
    return a


def get_booking(db, clinic_id, appointment_id):
    return _get_appointment(db, clinic_id, appointment_id)


def list_bookings(db: Session, clinic_id: str, status: str | None = None,
                  date_from: datetime | None = None, date_to: datetime | None = None,
                  specialist_id: str | None = None, customer_id: str | None = None,
                  offset: int = 0, limit: int = 50) -> tuple[list[Appointment], int]:
    q = db.query(Appointment).filter_by(clinic_id=clinic_id)
    if status:
        q = q.filter_by(status=status)
    if specialist_id:
        q = q.filter_by(specialist_id=specialist_id)
    if customer_id:
        q = q.filter_by(customer_id=customer_id)
    if date_from:
        q = q.filter(Appointment.start_at >= date_from)
    if date_to:
        q = q.filter(Appointment.start_at <= date_to)
    total = q.count()
    return (q.order_by(Appointment.start_at).offset(offset).limit(limit).all(), total)


def create_temp_booking(db: Session, clinic_id: str, customer_id: str,
                        service_id: str, specialist_id: str, start_at: datetime,
                        source_channel: str | None = "panel",
                        created_by: str | None = None) -> Appointment:
    """Step 1: hold the slot. Expires unless confirmed in time."""
    svc = db.get(Service, service_id)
    if not svc or svc.clinic_id != clinic_id:
        raise NotFound("Service")
    customer_service.get_customer(db, clinic_id, customer_id)
    clinic_service.get_specialist(db, clinic_id, specialist_id)
    if service_id not in clinic_service.specialist_service_ids(db, clinic_id, specialist_id):
        raise ValidationFailed("This specialist does not offer this service")
    if start_at.tzinfo is None:
        start_at = start_at.replace(tzinfo=timezone.utc)
    if start_at < datetime.now(timezone.utc):
        raise ValidationFailed("Cannot book a slot in the past")

    # double-booking prevention: re-check inside the same transaction
    if not calendar_service.is_slot_free(db, clinic_id, service_id, specialist_id, start_at):
        raise SlotUnavailable()

    deposit = clinic_service.deposit_for(db, clinic_id, service_id)
    price = clinic_service.price_amount(db, clinic_id, service_id)
    expires = datetime.now(timezone.utc) + timedelta(
        minutes=get_settings().TEMP_BOOKING_EXPIRE_MINUTES)
    end_at = start_at + timedelta(minutes=svc.duration_minutes)

    a = Appointment(
        clinic_id=clinic_id, customer_id=customer_id, service_id=service_id,
        specialist_id=specialist_id, status=AppointmentStatus.TEMP,
        start_at=start_at, end_at=end_at, duration_minutes=svc.duration_minutes,
        price_amount=price, deposit_amount=deposit, expires_at=expires,
        source_channel=source_channel, created_by=created_by,
    )
    db.add(a)
    db.commit()
    db.refresh(a)
    return a


def confirm_booking(db: Session, clinic_id: str, appointment_id: str,
                    verified_payment_id: str | None = None,
                    skip_deposit: bool = False) -> Appointment:
    """Step 2: final confirmation. Requires a verified payment when a deposit is due."""
    a = _get_appointment(db, clinic_id, appointment_id)
    if a.status == AppointmentStatus.CONFIRMED:
        return a  # idempotent
    if a.status not in (AppointmentStatus.TEMP,):
        raise ValidationFailed(f"Cannot confirm an appointment in status '{a.status}'")
    exp = _aware(a.expires_at)
    if exp and exp < datetime.now(timezone.utc):
        raise ValidationFailed("This temporary booking has expired — please rebook")

    needs_deposit = a.deposit_amount > 0
    if needs_deposit and not verified_payment_id and not skip_deposit:
        from app.core.errors import PaymentNotVerified
        raise PaymentNotVerified()

    if verified_payment_id:
        from app.models.payment import Payment
        p = db.get(Payment, verified_payment_id)
        if not p or p.clinic_id != clinic_id or p.appointment_id != a.id:
            raise NotFound("Payment")
        if p.status not in ("gateway_verified", "manual_verified"):
            from app.core.errors import PaymentNotVerified
            raise PaymentNotVerified()

    a.status = AppointmentStatus.CONFIRMED
    a.expires_at = None
    db.commit()
    db.refresh(a)
    return a


def cancel_booking(db: Session, clinic_id: str, appointment_id: str,
                   reason: str, cancelled_by: str) -> Appointment:
    a = _get_appointment(db, clinic_id, appointment_id)
    if a.status in (AppointmentStatus.CANCELLED, AppointmentStatus.DONE):
        raise ValidationFailed(f"Cannot cancel an appointment in status '{a.status}'")
    a.status = AppointmentStatus.CANCELLED
    a.cancel_reason = reason[:250]
    a.created_by = cancelled_by  # keep actor on the record via audit log too
    db.commit()
    db.refresh(a)
    return a


def reschedule_booking(db: Session, clinic_id: str, appointment_id: str,
                       new_start: datetime) -> Appointment:
    a = _get_appointment(db, clinic_id, appointment_id)
    if a.status not in (AppointmentStatus.TEMP, AppointmentStatus.CONFIRMED):
        raise ValidationFailed(f"Cannot reschedule an appointment in status '{a.status}'")
    policy = clinic_service.get_policy(db, clinic_id)
    if a.status == AppointmentStatus.CONFIRMED:
        hours_left = (_aware(a.start_at) - datetime.now(timezone.utc)).total_seconds() / 3600
        if hours_left < policy.reschedule_until_hours:
            raise ValidationFailed(
                f"Rescheduling is only possible up to {policy.reschedule_until_hours}h before")
    if new_start.tzinfo is None:
        new_start = new_start.replace(tzinfo=timezone.utc)
    # free the old slot logically by testing against other bookings
    a.status = AppointmentStatus.CANCELLED  # temporarily out of the way
    db.flush()
    try:
        if not calendar_service.is_slot_free(db, clinic_id, a.service_id,
                                             a.specialist_id, new_start):
            raise SlotUnavailable()
    except SlotUnavailable:
        a.status = AppointmentStatus.CONFIRMED  # roll back
        db.commit()
        raise
    svc = db.get(Service, a.service_id)
    a.start_at = new_start
    a.end_at = new_start + timedelta(minutes=svc.duration_minutes)
    a.status = AppointmentStatus.CONFIRMED
    a.expires_at = None
    db.commit()
    db.refresh(a)
    return a


def expire_stale_temp_bookings(db: Session) -> int:
    """Called by the scheduler: frees slots held by expired temp bookings."""
    now = datetime.now(timezone.utc)
    stale = db.query(Appointment).filter(
        Appointment.status == AppointmentStatus.TEMP,
        Appointment.expires_at != None,  # noqa: E711
        Appointment.expires_at < now,
    ).all()
    for a in stale:
        a.status = AppointmentStatus.CANCELLED
        a.cancel_reason = "auto: deposit not paid in time"
    if stale:
        db.commit()
    return len(stale)


# ---------- waitlist ----------

def add_to_waitlist(db: Session, clinic_id: str, customer_id: str,
                    service_id: str | None = None, specialist_id: str | None = None,
                    preferred_from: datetime | None = None,
                    preferred_to: datetime | None = None,
                    note: str | None = None) -> WaitlistEntry:
    w = WaitlistEntry(clinic_id=clinic_id, customer_id=customer_id,
                      service_id=service_id, specialist_id=specialist_id,
                      preferred_from=preferred_from, preferred_to=preferred_to,
                      note=note[:250] if note else None)
    db.add(w)
    db.commit()
    db.refresh(w)
    return w


def list_waitlist(db: Session, clinic_id: str, status: str | None = "waiting") -> list[WaitlistEntry]:
    q = db.query(WaitlistEntry).filter_by(clinic_id=clinic_id)
    if status:
        q = q.filter_by(status=status)
    return q.order_by(WaitlistEntry.created_at).all()
