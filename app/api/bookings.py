"""Availability, temp booking, confirm, cancel, reschedule, waitlist."""
from datetime import datetime

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.errors import ValidationFailed
from app.db.session import get_db
from app.models.user import User
from app.schemas.booking import TempBookingIn
from app.services import audit_service, booking_service, calendar_service, clinic_service, notification_service

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.get("/slots")
def free_slots(service_id: str, date_from: str, date_to: str,
               specialist_id: str | None = None,
               user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        f = datetime.fromisoformat(date_from)
        t = datetime.fromisoformat(date_to)
    except ValueError:
        raise ValidationFailed("Dates must be ISO format")
    slots = calendar_service.free_slots(db, user.clinic_id, service_id, f, t, specialist_id)
    return {"count": len(slots), "slots": slots}


@router.post("/temp")
def create_temp(body: TempBookingIn, request: Request,
                user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from datetime import timezone
    start = datetime.fromisoformat(body.start_at)
    a = booking_service.create_temp_booking(
        db, user.clinic_id, body.customer_id, body.service_id, body.specialist_id,
        start, body.source_channel or "panel", created_by=f"panel:{user.username}")
    audit_service.log_change(db, user.clinic_id, user.username, "create_temp_booking",
                             "appointment", a.id, after={"status": a.status})
    return {"id": a.id, "status": a.status, "start_at": a.start_at.isoformat(),
            "price_amount": a.price_amount, "deposit_amount": a.deposit_amount,
            "expires_at": a.expires_at.isoformat() if a.expires_at else None}


@router.post("/{appointment_id}/confirm")
def confirm(appointment_id: str, user: User = Depends(get_current_user),
            db: Session = Depends(get_db)):
    payment = payment_service_confirmed(db, user.clinic_id, appointment_id)
    a = booking_service.confirm_booking(
        db, user.clinic_id, appointment_id, verified_payment_id=payment.id if payment else None,
        skip_deposit=(payment is None and _deposit_is_zero(db, user.clinic_id, appointment_id)))
    clinic = clinic_service.get_clinic(db, user.clinic_id)
    notification_service.notify_confirmation(db, user.clinic_id, clinic.name, a)
    audit_service.log_change(db, user.clinic_id, user.username, "confirm_booking",
                             "appointment", a.id, after={"status": "confirmed"})
    return {"id": a.id, "status": a.status}


def payment_service_confirmed(db, clinic_id, appointment_id):
    from app.services import payment_service
    return payment_service.confirmed_payment_for(db, clinic_id, appointment_id)


def _deposit_is_zero(db, clinic_id, appointment_id):
    a = booking_service.get_booking(db, clinic_id, appointment_id)
    return a.deposit_amount == 0


@router.post("/{appointment_id}/cancel")
def cancel(appointment_id: str, reason: str = "cancelled by staff",
           user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    a = booking_service.cancel_booking(db, user.clinic_id, appointment_id,
                                       reason, cancelled_by=user.username)
    clinic = clinic_service.get_clinic(db, user.clinic_id)
    notification_service.notify_cancellation(db, user.clinic_id, clinic.name, a)
    audit_service.log_change(db, user.clinic_id, user.username, "cancel_booking",
                             "appointment", a.id, after={"status": "cancelled"}, reason=reason)
    return {"id": a.id, "status": a.status}


@router.post("/{appointment_id}/reschedule")
def reschedule(appointment_id: str, new_start: str,
               user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    new = datetime.fromisoformat(new_start)
    a = booking_service.reschedule_booking(db, user.clinic_id, appointment_id, new)
    clinic = clinic_service.get_clinic(db, user.clinic_id)
    notification_service.notify_reschedule(db, user.clinic_id, clinic.name, a)
    audit_service.log_change(db, user.clinic_id, user.username, "reschedule_booking",
                             "appointment", a.id, after={"start_at": a.start_at.isoformat()})
    return {"id": a.id, "status": a.status, "start_at": a.start_at.isoformat()}


@router.get("")
def list_bookings(status: str | None = None, date_from: str | None = None,
                  date_to: str | None = None, page: int = 1, size: int = 20,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    f = datetime.fromisoformat(date_from) if date_from else None
    t = datetime.fromisoformat(date_to) if date_to else None
    items, total = booking_service.list_bookings(
        db, user.clinic_id, status, f, t, offset=(page - 1) * size, limit=size)
    return {"total": total, "page": page, "size": size,
            "items": [{"id": a.id, "status": a.status, "start_at": a.start_at.isoformat(),
                       "customer_id": a.customer_id, "service_id": a.service_id,
                       "specialist_id": a.specialist_id, "price_amount": a.price_amount,
                       "deposit_amount": a.deposit_amount} for a in items]}


@router.post("/waitlist")
def add_waitlist(customer_id: str, service_id: str | None = None,
                 specialist_id: str | None = None, note: str | None = None,
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    w = booking_service.add_to_waitlist(db, user.clinic_id, customer_id,
                                        service_id, specialist_id, note=note)
    return {"id": w.id, "status": w.status}


@router.get("/waitlist")
def list_waitlist(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = booking_service.list_waitlist(db, user.clinic_id)
    return [{"id": w.id, "customer_id": w.customer_id, "service_id": w.service_id,
             "status": w.status} for w in rows]
