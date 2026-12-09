"""Feature 5: record real costs per service — profit is only stated once costs exist."""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.growth.data_quality import assess
from app.growth.models import CostEntry


def add_cost(db: Session, clinic_id: str, amount: int, period: str,
             service_id: str | None = None, category: str | None = None,
             note: str | None = None) -> dict:
    if amount <= 0:
        return {"error": "amount must be positive"}
    if not period or len(period) != 7:  # YYYY-MM
        return {"error": "period must be YYYY-MM"}
    c = CostEntry(clinic_id=clinic_id, amount=amount, period=period,
                  service_id=service_id, category=category, note=note)
    db.add(c)
    db.commit()
    return {"id": c.id, "amount": c.amount, "period": c.period}


def cost_trend(db: Session, clinic_id: str, months: int = 6) -> dict:
    rows = db.query(CostEntry).filter_by(clinic_id=clinic_id).all()
    by_month = {}
    for r in rows:
        by_month[r.period] = by_month.get(r.period, 0) + r.amount
    out = [{"period": p, "total": t} for p, t in sorted(by_month.items())]
    return {"months": out[-months:]}


def costs_present(db: Session, clinic_id: str) -> bool:
    return db.query(CostEntry).filter_by(clinic_id=clinic_id).count() > 0
