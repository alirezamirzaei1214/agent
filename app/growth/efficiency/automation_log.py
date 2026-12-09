"""Feature 6: what the agent automated vs what needed a human."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.growth.models import AutomationEvent


def summary(db: Session, clinic_id: str, days: int = 7) -> dict:
    start = datetime.now(timezone.utc) - timedelta(days=days)
    rows = db.query(AutomationEvent).filter(
        AutomationEvent.clinic_id == clinic_id,
        AutomationEvent.created_at >= start).all()
    automated = sum(1 for r in rows if r.automated == "true")
    handoffs = sum(1 for r in rows if r.kind == "handoff")
    return {"period_days": days, "total_events": len(rows),
            "automated": automated, "human_handoffs": handoffs,
            "automation_rate": round(automated / len(rows) * 100, 1) if rows else None}
