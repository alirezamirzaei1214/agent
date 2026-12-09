"""The ONLY read-only data gateway for the advisor. No writes, ever."""
from sqlalchemy.orm import Session

from app.growth.base import bookings_in, period_range, revenue_confirmed
from app.growth.capacity.demand import quiet_times
from app.growth.capacity.occupancy import occupancy
from app.growth.efficiency.pending_tasks import pending
from app.growth.lead_conversion.followup import followup_list
from app.growth.retention.segments import segment


def read_only_snapshot(db: Session, clinic_id: str, days: int = 30) -> dict:
    start, end = period_range(days)
    appts = bookings_in(db, clinic_id, start, end).all()
    confirmed = [a for a in appts if a.status == "confirmed"]
    cancelled = [a for a in appts if a.status == "cancelled"]
    return {
        "period_days": days,
        "bookings": len(appts),
        "confirmed": len(confirmed),
        "cancelled": len(cancelled),
        "revenue": revenue_confirmed(db, clinic_id, start, end),
        "occupancy": occupancy(db, clinic_id, days=min(days, 7)),
        "quiet_times": quiet_times(db, clinic_id, days=days),
        "segments": segment(db, clinic_id),
        "stale_leads": followup_list(db, clinic_id),
        "pending": pending(db, clinic_id),
    }
