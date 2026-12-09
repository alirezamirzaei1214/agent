"""Advisor analysis tools — each returns findings WITH evidence."""
from sqlalchemy.orm import Session

from app.growth.advisor.data_gateway import read_only_snapshot
from app.growth.base import bookings_in, period_range
from app.growth.data_quality import assess
from app.growth.lead_conversion.followup import followup_list


def service_trends(db: Session, clinic_id: str, days: int = 30) -> dict:
    from app.services import clinic_service
    snap = read_only_snapshot(db, clinic_id, days)
    if snap["bookings"] < 5:
        return {"finding": None,
                "evidence": f"only {snap['bookings']} bookings in {days} days",
                "confidence": "none",
                "message": "Not enough booking history for service trends."}
    counts = {}
    for a in db.query(__import__("app.models.appointment", fromlist=["Appointment"]).Appointment).filter_by(clinic_id=clinic_id).all():
        if a.status == "confirmed":
            counts[a.service_id] = counts.get(a.service_id, 0) + 1
    top = sorted(counts.items(), key=lambda x: -x[1])[:3]
    names = {s.id: s.name for s in clinic_service.list_services(db, clinic_id)}
    return {"finding": [{"service": names.get(sid, sid), "confirmed_bookings": c} for sid, c in top],
            "evidence": f"{snap['confirmed']} confirmed bookings in {days} days",
            "confidence": assess(5, snap["bookings"])["confidence"]}


def best_channel(db: Session, clinic_id: str, days: int = 30) -> dict:
    snap = read_only_snapshot(db, clinic_id, days)
    appts = bookings_in(db, clinic_id, *period_range(days)).all()
    if not appts:
        return {"finding": None, "confidence": "none",
                "message": "No bookings in the period."}
    by_ch = {}
    for a in appts:
        by_ch[a.source_channel or "unknown"] = by_ch.get(a.source_channel or "unknown", 0) + 1
    best = max(by_ch, key=by_ch.get)
    return {"finding": {"channel": best, "bookings": by_ch[best], "all": by_ch},
            "evidence": f"{len(appts)} bookings analysed",
            "confidence": assess(5, len(appts))["confidence"]}




def unconverted_leads(db: Session, clinic_id: str) -> dict:
    leads = followup_list(db, clinic_id)
    return {"finding": {"count": len(leads),
                        "oldest_waiting_days": max((l["days_waiting"] for l in leads), default=0)},
            "evidence": "leads with no booking for 3+ days",
            "confidence": "high" if leads else "medium",
            "message": ("Contact these leads — they asked but never booked."
                        if leads else "No stale leads right now.")}


def quiet_slots(db: Session, clinic_id: str, days: int = 30) -> dict:
    snap = read_only_snapshot(db, clinic_id, days)
    qt = snap["quiet_times"]
    return {"finding": {"quiet_hours": qt["quiet_hours"], "quiet_days": qt["quiet_days"]},
            "evidence": f"{qt['period_days']} days of booking times analysed",
            "confidence": assess(10, snap["confirmed"])["confidence"],
            "message": "Consider promotions or reminder pushes into these hours."}
