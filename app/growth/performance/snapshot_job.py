"""Daily metric snapshot — called by the scheduler."""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.growth.base import period_range
from app.growth.models import MetricSnapshot
from app.growth.performance.metrics import compute


def snapshot_today(db: Session, clinic_id: str) -> str:
    start, end = period_range(1)
    metrics = compute(db, clinic_id, start, end)
    day = datetime.now(timezone.utc).date().isoformat()
    existing = db.query(MetricSnapshot).filter_by(clinic_id=clinic_id, day=day).first()
    if existing:
        existing.metrics = metrics
    else:
        db.add(MetricSnapshot(clinic_id=clinic_id, day=day, metrics=metrics))
    db.commit()
    return day
