"""Specialists, work schedules, time off, and which services each offers."""
from datetime import datetime, time

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class Specialist(BaseModel, ClinicMixin):
    __tablename__ = "specialists"

    full_name: Mapped[str] = mapped_column(String(120))
    title: Mapped[str | None] = mapped_column(String(80))  # doctor, technician...
    phone: Mapped[str | None] = mapped_column(String(20))
    bio: Mapped[str | None] = mapped_column(String(500))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class SpecialistService(BaseModel, ClinicMixin):
    """Which specialist offers which service."""
    __tablename__ = "specialist_services"

    specialist_id: Mapped[str] = mapped_column(ForeignKey("specialists.id"), index=True)
    service_id: Mapped[str] = mapped_column(ForeignKey("services.id"), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    branch_id: Mapped[str | None] = mapped_column(String(36), index=True)


class WorkSchedule(BaseModel, ClinicMixin):
    """Weekly schedule: weekday 0=Saturday .. 6=Friday (or Mon-Sun per clinic locale)."""
    __tablename__ = "work_schedules"

    specialist_id: Mapped[str] = mapped_column(ForeignKey("specialists.id"), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    branch_id: Mapped[str | None] = mapped_column(String(36), index=True)
    weekday: Mapped[int] = mapped_column(Integer)  # 0..6
    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)
    slot_minutes: Mapped[int] = mapped_column(Integer, default=30)  # slot length in minutes
    break_start: Mapped[time | None] = mapped_column(Time)
    break_end: Mapped[time | None] = mapped_column(Time)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class TimeOff(BaseModel, ClinicMixin):
    """Specialist or whole-branch time off within a range."""
    __tablename__ = "time_offs"

    specialist_id: Mapped[str | None] = mapped_column(ForeignKey("specialists.id"), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    branch_id: Mapped[str | None] = mapped_column(String(36), index=True)
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    reason: Mapped[str | None] = mapped_column(String(200))
