"""Feature 1: the funnel — question -> enquiry -> deposit -> booking."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.growth.base import bookings_in, customers_count, payments_in, period_range
from app.models.customer import Lead
from app.models.payment import Payment


def funnel(db: Session, clinic_id: str, days: int = 30) -> dict:
    start, end = period_range(days)
    total_customers = customers_count(db, clinic_id)
    leads = db.query(Lead).filter_by(clinic_id=clinic_id).count()
    converted = db.query(Lead).filter_by(clinic_id=clinic_id, status="converted").count()
    booked = bookings_in(db, clinic_id, start, end).count()
    paid = payments_in(db, clinic_id, start, end).filter(
        Payment.status.in_(["gateway_verified", "manual_verified"])).count()
    stages = [
        {"stage": "enquiries (leads)", "count": leads},
        {"stage": "bookings made", "count": booked},
        {"stage": "deposits paid", "count": paid},
        {"stage": "converted leads", "count": converted},
    ]
    return {"period_days": days, "total_customers": total_customers,
            "stages": stages,
            "enquiry_to_booking": round(booked / leads, 3) if leads else None}
