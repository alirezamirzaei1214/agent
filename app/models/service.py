"""Service and its verified price — the only price source the agent may use."""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class Service(BaseModel, ClinicMixin):
    __tablename__ = "services"

    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str | None] = mapped_column(String(100))  # laser, injectables, skin...
    description: Mapped[str | None] = mapped_column(Text)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30)
    buffer_minutes: Mapped[int] = mapped_column(Integer, default=0)  # gap after the service
    deposit_amount: Mapped[int] = mapped_column(Integer, default=0)  # minor units; 0 = no deposit
    requires_room: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ServicePrice(BaseModel, ClinicMixin):
    """Verified price of a service — the agent reads only the latest active price."""
    __tablename__ = "service_prices"

    service_id: Mapped[str] = mapped_column(String(36), ForeignKey("services.id"), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    amount: Mapped[int] = mapped_column(Integer)  # minor units
    effective_from: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    is_current: Mapped[bool] = mapped_column(Boolean, default=True)
    note: Mapped[str | None] = mapped_column(String(255))
