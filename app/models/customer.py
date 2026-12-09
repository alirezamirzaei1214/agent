"""Customers, communication consent and leads."""
from sqlalchemy import Boolean, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class Customer(BaseModel, ClinicMixin):
    __tablename__ = "customers"

    full_name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(20), index=True)  # normalised, see text_utils.normalize_phone
    telegram_id: Mapped[str | None] = mapped_column(String(64), index=True)
    instagram_id: Mapped[str | None] = mapped_column(String(64))
    email: Mapped[str | None] = mapped_column(String(120))
    birth_date: Mapped[str | None] = mapped_column(String(10))  # YYYY-MM-DD
    notes: Mapped[str | None] = mapped_column(Text)
    tags: Mapped[list] = mapped_column(JSON, default=list)
    communication_consent: Mapped[bool] = mapped_column(Boolean, default=False)  # consent for calls/messages
    consent_at: Mapped[str | None] = mapped_column(String(30))
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False)
    # duplicate-phone check happens in the service layer


class ConsentLog(BaseModel, ClinicMixin):
    """History of the customer's communication consent."""
    __tablename__ = "consent_logs"

    customer_id: Mapped[str] = mapped_column(String(36), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    granted: Mapped[bool] = mapped_column(Boolean)
    channel: Mapped[str] = mapped_column(String(30))  # channel where consent was captured
    source_text: Mapped[str | None] = mapped_column(String(255))


class Lead(BaseModel, ClinicMixin):
    """Prospect: asked a question but has not booked yet (growth feature 1)."""
    __tablename__ = "leads"

    customer_id: Mapped[str | None] = mapped_column(String(36), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    source_channel: Mapped[str] = mapped_column(String(30))
    interest: Mapped[str | None] = mapped_column(String(200))  # service of interest
    status: Mapped[str] = mapped_column(String(30), default="new")  # new/contacted/converted/lost
    last_contact_at: Mapped[str | None] = mapped_column(String(30))
    note: Mapped[str | None] = mapped_column(Text)
