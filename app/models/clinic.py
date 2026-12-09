"""Clinic, branch, room/device and cancellation & deposit policies."""
from datetime import datetime

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel


class Clinic(BaseModel):
    __tablename__ = "clinics"

    name: Mapped[str] = mapped_column(String(200))
    phone: Mapped[str | None] = mapped_column(String(20))
    address: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    settings: Mapped[dict] = mapped_column(JSON, default=dict)  # free-form clinic settings


class Branch(BaseModel):
    __tablename__ = "branches"

    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    name: Mapped[str] = mapped_column(String(200))
    phone: Mapped[str | None] = mapped_column(String(20))
    address: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Room(BaseModel):
    """Treatment room or device (e.g. laser machine)."""
    __tablename__ = "rooms"

    branch_id: Mapped[str] = mapped_column(String(36), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    name: Mapped[str] = mapped_column(String(120))
    kind: Mapped[str] = mapped_column(String(30), default="room")  # room | device
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ClinicPolicy(BaseModel):
    """Cancellation, deposit and policy rules — the official source for agent answers."""
    __tablename__ = "clinic_policies"

    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    branch_id: Mapped[str | None] = mapped_column(String(36), index=True)
    deposit_required: Mapped[bool] = mapped_column(Boolean, default=False)
    deposit_default_amount: Mapped[int] = mapped_column(Integer, default=0)  # in pence/cents (minor units)
    cancel_free_until_hours: Mapped[int] = mapped_column(Integer, default=24)
    cancel_penalty_percent: Mapped[int] = mapped_column(Integer, default=0)
    reschedule_until_hours: Mapped[int] = mapped_column(Integer, default=12)
    rules_text: Mapped[str | None] = mapped_column(Text)  #
