"""Clinic, service and specialist schemas."""
from pydantic import BaseModel, Field


class ClinicIn(BaseModel):
    name: str
    phone: str | None = None
    address: str | None = None


class ClinicOut(ClinicIn):
    id: str
    is_active: bool = True


class BranchIn(BaseModel):
    name: str
    phone: str | None = None
    address: str | None = None


class ServiceIn(BaseModel):
    name: str
    category: str | None = None
    description: str | None = None
    duration_minutes: int = Field(30, ge=5, le=480)
    buffer_minutes: int = Field(0, ge=0, le=120)
    deposit_amount: int = Field(0, ge=0)
    requires_room: bool = False


class ServiceOut(ServiceIn):
    id: str
    is_active: bool = True


class ServicePriceIn(BaseModel):
    amount: int = Field(..., ge=0)
    note: str | None = None


class SpecialistIn(BaseModel):
    full_name: str
    title: str | None = None
    phone: str | None = None
    bio: str | None = None


class SpecialistOut(SpecialistIn):
    id: str
    is_active: bool = True


class WorkScheduleIn(BaseModel):
    specialist_id: str
    weekday: int = Field(..., ge=0, le=6)  # 0=Saturday
    start_time: str   # "09:00"
    end_time: str     # "18:00"
    slot_minutes: int = Field(30, ge=5, le=240)
    break_start: str | None = None
    break_end: str | None = None


class PolicyIn(BaseModel):
    deposit_required: bool = False
    deposit_default_amount: int = 0
    cancel_free_until_hours: int = 24
    cancel_penalty_percent: int = 0
    reschedule_until_hours: int = 12
    rules_text: str | None = None
