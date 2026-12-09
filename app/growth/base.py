"""Safe data reading for all growth features: clinic-scoped, period-filtered."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.constants import AppointmentStatus
from app.models.appointment import Appointment
from app.models.customer import Customer
from app.models.payment import Payment


def period_range(days: int = 30) -> tuple[datetime, datetime]:
    end = datetime.now(timezone.utc)
    return end - timedelta(days=days), end


def bookings_in(db: Session, clinic_id: str, start: datetime, end: datetime):
    return db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.created_at >= start, Appointment.created_at <= end)


def payments_in(db: Session, clinic_id: str, start: datetime, end: datetime):
    return db.query(Payment).filter(
        Payment.clinic_id == clinic_id,
        Payment.created_at >= start, Payment.created_at <= end)


def customers_count(db: Session, clinic_id: str) -> int:
    return db.query(Customer).filter_by(clinic_id=clinic_id).count()


def revenue_confirmed(db: Session, clinic_id: str, start: datetime, end: datetime) -> int:
    """Revenue = verified payments only (pending receipts never count)."""
    rows = payments_in(db, clinic_id, start, end).filter(
        Payment.status.in_(["gateway_verified", "manual_verified"])).all()
    return sum(r.amount for r in rows)
