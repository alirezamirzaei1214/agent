"""Feature 6: estimated staff time saved — the per-event minutes are configurable."""
import os

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.growth.models import AutomationEvent


MINUTES = {
    "agent_reply": int(os.getenv("MINUTES_PER_AGENT_REPLY", "3")),
    "lead_tracked": 2,
    "reminder": 2,
    "waitlist_match": 5,
}


def time_saved(db: Session, clinic_id: str, days: int = 30) -> dict:
    start = datetime.now(timezone.utc) - timedelta(days=days)
    rows = db.query(AutomationEvent).filter(
        AutomationEvent.clinic_id == clinic_id,
        AutomationEvent.created_at >= start,
        AutomationEvent.automated == "true").all()
    total = sum(MINUTES.get(r.kind, 1) * (1 if r.automated == "true" else 0) for r in rows)
    return {"period_days": days, "events": len(rows),
            "minutes_saved": total,
            "hours_saved": round(total / 60, 1),
            "note": "Estimate uses configurable minutes per event type "
                    "(MINUTES_PER_AGENT_REPLY in .env)."}
