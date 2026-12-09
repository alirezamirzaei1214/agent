"""Growth-feature tables: costs, campaigns, automation events, metric snapshots."""
from sqlalchemy import JSON, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class CostEntry(BaseModel, ClinicMixin):
    """Real costs per service/category — profit is only stated once costs exist."""
    __tablename__ = "cost_entries"

    service_id: Mapped[str | None] = mapped_column(String(36), index=True)
    category: Mapped[str | None] = mapped_column(String(80))  # supplies, rent, staff...
    amount: Mapped[int] = mapped_column(Integer)  # minor units
    period: Mapped[str] = mapped_column(String(20))  # YYYY-MM
    note: Mapped[str | None] = mapped_column(String(255))


class Campaign(BaseModel, ClinicMixin):
    """Retention campaigns — only for customers who granted consent."""
    __tablename__ = "growth_campaigns"

    name: Mapped[str] = mapped_column(String(120))
    channel: Mapped[str] = mapped_column(String(30))
    segment: Mapped[str] = mapped_column(String(40))  # loyal / at_risk / inactive
    status: Mapped[str] = mapped_column(String(20), default="draft")  # draft/sent
    message_text: Mapped[str | None] = mapped_column(Text)
    sent_count: Mapped[int] = mapped_column(Integer, default=0)
    returned_count: Mapped[int] = mapped_column(Integer, default=0)


class AutomationEvent(BaseModel, ClinicMixin):
    """Every automated action vs human referral — feeds the efficiency feature."""
    __tablename__ = "automation_events"

    kind: Mapped[str] = mapped_column(String(40))  # agent_reply / handoff / reminder...
    automated: Mapped[str] = mapped_column(String(5), default="true")
    channel: Mapped[str | None] = mapped_column(String(30))
    ref_id: Mapped[str | None] = mapped_column(String(36))
    minutes_saved: Mapped[int] = mapped_column(Integer, default=0)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)


class MetricSnapshot(BaseModel, ClinicMixin):
    """Daily metrics snapshot — trend charts read these."""
    __tablename__ = "metric_snapshots"

    day: Mapped[str] = mapped_column(String(10), index=True)  # YYYY-MM-DD
    metrics: Mapped[dict] = mapped_column(JSON)


class AdvisorReport(BaseModel, ClinicMixin):
    """Weekly advisor output: top opportunities with evidence."""
    __tablename__ = "advisor_reports"

    period: Mapped[str] = mapped_column(String(20))  # YYYY-Www
    report: Mapped[dict] = mapped_column(JSON)
