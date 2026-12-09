"""Growth features API — read-only over core data."""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.growth.data_quality import assess
from app.growth.efficiency import automation_log, pending_tasks, time_saved
from app.growth.lead_conversion import followup, funnel, tracker
from app.growth.capacity import occupancy, demand, waitlist_matcher
from app.growth.profitability import costs as profit_costs, margin, opportunities
from app.growth.retention import campaigns, return_tracking, segments
from app.growth.performance import metrics, trends
from app.growth.advisor import advisor_agent, evidence, weekly_report

router = APIRouter(prefix="/growth", tags=["growth"])


@router.get("/lead-conversion/funnel")
def lead_funnel(days: int = 30, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    return funnel.funnel(db, user.clinic_id, days)


@router.get("/lead-conversion/followups")
def lead_followups(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return followup.followup_list(db, user.clinic_id)


@router.get("/capacity/occupancy")
def capacity_occupancy(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return occupancy.occupancy(db, user.clinic_id)


@router.get("/capacity/demand")
def capacity_demand(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return demand.quiet_times(db, user.clinic_id)


@router.get("/retention/segments")
def retention_segments(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return segments.segment(db, user.clinic_id)


@router.post("/retention/campaigns")
def create_campaign(name: str, segment_name: str, message_text: str,
                    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return campaigns.create_campaign(db, user.clinic_id, name, segment_name, message_text)


@router.post("/retention/campaigns/{campaign_id}/send")
def send_campaign(campaign_id: str, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    return campaigns.send_campaign(db, user.clinic_id, campaign_id)


@router.get("/performance")
def performance(days: int = 30, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    start, end = trends.period_range = (datetime.now(timezone.utc) - timedelta(days=days),
                                        datetime.now(timezone.utc))
    return metrics.compute(db, user.clinic_id, start, end)


@router.get("/performance/trends")
def performance_trends(days: int = 30, user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    return trends.compare_periods(db, user.clinic_id, days)


@router.get("/performance/channels")
def performance_channels(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    start, end = (datetime.now(timezone.utc) - timedelta(days=30), datetime.now(timezone.utc))
    return trends.by_channel(db, user.clinic_id, start, end)


@router.get("/profitability/costs")
def costs_trend(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return profit_costs.cost_trend(db, user.clinic_id)


@router.post("/profitability/costs")
def add_cost(amount: int, period: str, service_id: str | None = None,
             category: str | None = None, user: User = Depends(get_current_user),
             db: Session = Depends(get_db)):
    return profit_costs.add_cost(db, user.clinic_id, amount, period, service_id, category)


@router.get("/profitability/margin")
def profitability_margin(days: int = 30, user: User = Depends(get_current_user),
                         db: Session = Depends(get_db)):
    return margin.margin(db, user.clinic_id, days)


@router.get("/profitability/opportunities")
def profitability_opportunities(user: User = Depends(get_current_user),
                                db: Session = Depends(get_db)):
    return opportunities.opportunities(db, user.clinic_id)


@router.get("/efficiency")
def efficiency_summary(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"automation": automation_log.summary(db, user.clinic_id),
            "time_saved": time_saved.time_saved(db, user.clinic_id),
            "pending": pending_tasks.pending(db, user.clinic_id)}


@router.get("/advisor/ask")
def advisor_ask(q: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return evidence.with_evidence(db, user.clinic_id, q)


@router.post("/advisor/weekly")
def advisor_weekly(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return weekly_report.build_weekly(db, user.clinic_id)
