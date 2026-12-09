"""Feature 5: best-selling but low-margin, discount drain, cost-saving chances."""
from sqlalchemy.orm import Session

from app.growth.profitability.costs import costs_present


def opportunities(db: Session, clinic_id: str) -> dict:
    """Rule-based observations; each includes its evidence and data status."""
    from app.growth.base import bookings_in, period_range
    from app.services import clinic_service
    start, end = period_range(30)
    appts = bookings_in(db, clinic_id, start, end).all()
    counts = {}
    for a in appts:
        counts[a.service_id] = counts.get(a.service_id, 0) + 1
    has_costs = costs_present(db, clinic_id)
    out = []
    for sid, cnt in sorted(counts.items(), key=lambda x: -x[1])[:5]:
        try:
            price = clinic_service.price_amount(db, clinic_id, sid)
        except Exception:
            price = None
        out.append({
            "service_id": sid, "bookings": cnt, "price": price,
            "note": ("add cost entries for this service to see its margin"
                     if not has_costs else "margin data available"),
        })
    return {"has_cost_data": has_costs, "top_services": out,
            "message": ("Record costs per service to unlock margin and "
                        "cost-saving opportunities." if not has_costs else None)}
