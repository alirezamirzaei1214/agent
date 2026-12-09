"""Appointments and the waitlist."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class Appointment(BaseModel, ClinicMixin):
    __tablename__ = "appointments"
    __table_args__ = (
        # concurrent-booking prevention is enforced in the service layer
        Index("ix_appt_specialist_time", "specialist_id", "start_at"),
        Index("ix_appt_clinic_time", "clinic_id", "start_at"),
    )

    branch_id: Mapped[str | None] = mapped_column(String(36), index=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    specialist_id: Mapped[str | None] = mapped_column(ForeignKey("specialists.id"), index=True)
    service_id: Mapped[str] = mapped_column(ForeignKey("services.id"), index=True)
    room_id: Mapped[str | None] = mapped_column(String(36))
    status: Mapped[str] = mapped_column(String(20), default="temp", index=True)  # temp/confirmed/...
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)  # UTC
    end_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    duration_minutes: Mapped[int] = mapped_column(Integer)
    price_amount: Mapped[int] = mapped_column(Integer)     # price at booking time (minor units)
    deposit_amount: Mapped[int] = mapped_column(Integer, default=0)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))  # temp booking expiry
    source_channel: Mapped[str | None] = mapped_column(String(30))  # originating channel
    created_by: Mapped[str | None] = mapped_column(String(20))      # agent | panel:username
    cancel_reason: Mapped[str | None] = mapped_column(String(255))
    notes: Mapped[str | None] = mapped_column(Text)


class WaitlistEntry(BaseModel, ClinicMixin):
    """Waitlist: customer willing to take a freed slot (growth feature 2)."""
    __tablename__ = "waitlist_entries"

    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    service_id: Mapped[str | None] = mapped_column(ForeignKey("services.id"))
    specialist_id: Mapped[str | None] = mapped_column(ForeignKey("specialists.id"))
    preferred_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    preferred_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(20), default="waiting")  # waiting/notified/matched/expired
    note: Mapped[str | None] = mapped_column(String(255))
