"""Feature 5: estimated margin — stated ONLY with real cost data (never guessed)."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.growth.base import bookings_in, revenue_confirmed
from app.growth.data_quality import assess
from app.growth.profitability.costs import costs_present


def margin(db: Session, clinic_id: str, days: int = 30) -> dict:
    start, end = period_range = (datetime.now(timezone.utc) - timedelta(days=days),
                                 datetime.now(timezone.utc))
    appts = bookings_in(db, clinic_id, start, end).filter_by(status="confirmed").all()
    revenue = revenue_confirmed(db, clinic_id, start, end)
    dq = assess(min_bookings=5, bookings=len(appts),
                min_costs=True, costs_present=costs_present(db, clinic_id))
    if not dq["sufficient"]:
        return {"sufficient": False, "confidence": "none",
                "message": "Not enough data or no real costs recorded — "
                           "margin cannot be stated.", "issues": dq["issues"]}
    return {"sufficient": True, "confidence": dq["confidence"],
            "revenue": revenue,
            "message": "Margin shown is ESTIMATED until every cost category is recorded."}
