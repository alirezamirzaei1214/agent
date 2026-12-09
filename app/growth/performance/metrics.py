"""Performance metrics: revenue, new vs returning, top services, cancellation, conversion."""
from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.constants import AppointmentStatus
from app.growth.base import bookings_in, customers_count, payments_in
from app.models.appointment import Appointment


def compute(db: Session, clinic_id: str, start: datetime, end: datetime) -> dict:
    appts = bookings_in(db, clinic_id, start, end).all()
    confirmed = [a for a in appts if a.status == AppointmentStatus.CONFIRMED]
    cancelled = [a for a in appts if a.status == AppointmentStatus.CANCELLED]

    revenue = payments_in(db, clinic_id, start, end).filter(
        Payment.status.in_(["gateway_verified", "manual_verified"])).with_entities(
        func.sum(Payment.amount)).scalar() or 0

    # new vs returning customers (first booking inside this period = new)
    customer_ids = {a.customer_id for a in confirmed}
    new_count = 0
    for cid in customer_ids:
        first = db.query(func.min(Appointment.created_at)).filter(
            Appointment.clinic_id == clinic_id, Appointment.customer_id == cid).scalar()
        if first and start <= first.replace(tzinfo=timezone.utc) <= end:
            new_count += 1

    # top services by confirmed bookings
    svc_counts = {}
    for a in confirmed:
        svc_counts[a.service_id] = svc_counts.get(a.service_id, 0) + 1
    top = sorted(svc_counts.items(), key=lambda x: -x[1])[:5]

    return {
        "period": {"from": start.date().isoformat(), "to": end.date().isoformat()},
        "bookings": len(appts),
        "confirmed": len(confirmed),
        "cancelled": len(cancelled),
        "cancel_rate": round(len(cancelled) / len(appts), 3) if appts else None,
        "revenue": revenue,
        "new_customers": new_count,
        "returning_customers": len(customer_ids) - new_count,
        "top_services": [{"service_id": sid, "count": c} for sid, c in top],
    }


from app.models.payment import Payment  # noqa: E402
