"""Weekly advisor report: the three most important opportunities."""
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.growth.advisor import tools as advisor_tools
from app.growth.advisor.data_gateway import read_only_snapshot
from app.growth.models import AdvisorReport


def build_weekly(db: Session, clinic_id: str) -> dict:
    snap = read_only_snapshot(db, clinic_id, 7)
    opportunities = []
    leads = advisor_tools.unconverted_leads(db, clinic_id)
    if leads.get("finding", {}).get("count"):
        opportunities.append({
            "title": f"{leads['finding']['count']} stale leads to contact",
            "why": "They asked but never booked — the cheapest revenue you have.",
            "confidence": leads.get("confidence")})
    quiet = advisor_tools.quiet_slots(db, clinic_id)
    if quiet.get("finding", {}).get("quiet_hours"):
        opportunities.append({
            "title": f"Quiet hours: {quiet['finding']['quiet_hours']}",
            "why": "Fill these slots with reminders or offers.",
            "confidence": quiet.get("confidence")})
    pending = snap.get("pending", {})
    if pending.get("payments_awaiting_verification"):
        opportunities.append({
            "title": f"{pending['payments_awaiting_verification']} payments to verify",
            "why": "Unverified receipts block appointment confirmations.",
            "confidence": "high"})
    report = {"week_of": datetime.now(timezone.utc).date().isoformat(),
              "bookings": snap["bookings"], "revenue": snap["revenue"],
              "opportunities": opportunities[:3],
              "honesty_note": "Opportunities shown only where data is sufficient."}
    week = datetime.now(timezone.utc).isocalendar()
    r = AdvisorReport(clinic_id=clinic_id, period=f"{week[0]}-W{week[1]:02d}", report=report)
    db.add(r)
    db.commit()
    return report
