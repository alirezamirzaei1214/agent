"""Feature 1: why leads did not convert + the follow-up list with next action."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.customer import Lead


def followup_list(db: Session, clinic_id: str, stale_days: int = 3) -> list[dict]:
    """New/contacted leads with no booking after N days — call them."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=stale_days)
    rows = db.query(Lead).filter(
        Lead.clinic_id == clinic_id,
        Lead.status.in_(["new", "contacted"]),
        Lead.created_at < cutoff,
    ).order_by(Lead.created_at).all()
    out = []
    for l in rows:
        days_waiting = (datetime.now(timezone.utc) - l.created_at.replace(
            tzinfo=timezone.utc)).days
        out.append({
            "lead_id": l.id, "customer_id": l.customer_id,
            "channel": l.source_channel, "interest": l.interest,
            "days_waiting": days_waiting,
            "suggested_action": ("call now — high interest"
                                 if l.interest else "send a follow-up message"),
        })
    return out


def loss_reasons(db: Session, clinic_id: str) -> dict:
    lost = db.query(Lead).filter_by(clinic_id=clinic_id, status="lost").all()
    reasons = {}
    for l in lost:
        key = (l.note or "no reason recorded")[:60]
        reasons[key] = reasons.get(key, 0) + 1
    return reasons
