"""Notification logs and channel accounts."""
from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class NotificationLog(BaseModel, ClinicMixin):
    """Every notification sent — for retries and deduplication."""
    __tablename__ = "notification_logs"

    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    customer_id: Mapped[str | None] = mapped_column(ForeignKey("customers.id"), index=True)
    appointment_id: Mapped[str | None] = mapped_column(String(36), index=True)
    channel: Mapped[str] = mapped_column(String(30))
    kind: Mapped[str] = mapped_column(String(40))  # confirm/reminder/cancel/staff_alert
    body: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="queued")  # queued/sent/failed
    attempts: Mapped[int] = mapped_column(Integer, default=0)  # attempt count
    last_error: Mapped[str | None] = mapped_column(String(255))
    dedup_key: Mapped[str | None] = mapped_column(String(120), index=True)  # dedup key


class ChannelAccount(BaseModel, ClinicMixin):
    """Clinic account per channel (telegram bot token, whatsapp number...)."""
    __tablename__ = "channel_accounts"

    channel: Mapped[str] = mapped_column(String(30), index=True)
    branch_id: Mapped[str | None] = mapped_column(String(36), index=True)
    handle: Mapped[str | None] = mapped_column(String(120))  # @bot handle or phone number
    credentials: Mapped[str | None] = mapped_column(Text)    # encrypted in Part 4 (channels)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
