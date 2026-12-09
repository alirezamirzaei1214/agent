"""audit_log and processed events (idempotency)."""
from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class AuditLog(BaseModel, ClinicMixin):
    """Every sensitive change: who, what, from->to, why."""
    __tablename__ = "audit_logs"

    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    actor: Mapped[str] = mapped_column(String(64))      # username or agent
    action: Mapped[str] = mapped_column(String(60), index=True)  # cancel_apointment, verify_payment...
    entity_type: Mapped[str] = mapped_column(String(40))
    entity_id: Mapped[str] = mapped_column(String(36), index=True)
    before: Mapped[dict | None] = mapped_column(JSON)
    after: Mapped[dict | None] = mapped_column(JSON)
    reason: Mapped[str | None] = mapped_column(String(255))  # mandatory reason for manual actions
    ip: Mapped[str | None] = mapped_column(String(45))


class ProcessedEvent(BaseModel):
    """Processed events (webhooks and scheduler jobs) — the same key is never processed twice."""
    __tablename__ = "processed_events"

    event_key: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    event_type: Mapped[str] = mapped_column(String(40))
    payload: Mapped[dict | None] = mapped_column(JSON)
    result: Mapped[str | None] = mapped_column(Text)
