"""Clinic catalogue: services, verified prices, specialists, schedules, policies.

THE ONLY PLACE ALLOWED TO TOUCH PRICES. The agent reads prices through
info_tools, which calls this service — nowhere else may quote a price.
"""
from datetime import datetime, time, timedelta, timezone

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.constants import AppointmentStatus
from app.core.errors import NotFound, ValidationFailed
from app.models.appointment import Appointment
from app.models.clinic import Branch, Clinic, ClinicPolicy, Room
from app.models.service import Service, ServicePrice
from app.models.staff import Specialist, SpecialistService, TimeOff, WorkSchedule


# ---------- clinic / branch ----------

def get_clinic(db: Session, clinic_id: str) -> Clinic:
    clinic = db.get(Clinic, clinic_id)
    if not clinic:
        raise NotFound("Clinic")
    return clinic


def update_clinic(db: Session, clinic: Clinic, data: dict) -> Clinic:
    for k, v in data.items():
        if v is not None:
            setattr(clinic, k, v)
    db.commit()
    db.refresh(clinic)
    return clinic


def list_branches(db: Session, clinic_id: str) -> list[Branch]:
    return db.query(Branch).filter_by(clinic_id=clinic_id).all()


def create_branch(db: Session, clinic_id: str, data: dict) -> Branch:
    b = Branch(clinic_id=clinic_id, **data)
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


def list_rooms(db: Session, clinic_id: str) -> list[Room]:
    return db.query(Room).filter_by(clinic_id=clinic_id).all()


def create_room(db: Session, clinic_id: str, data: dict) -> Room:
    r = Room(clinic_id=clinic_id, **data)
    db.add(r)
    db.commit()
    db.refresh(r)
    return r


# ---------- policy ----------

def get_policy(db: Session, clinic_id: str) -> ClinicPolicy:
    p = db.query(ClinicPolicy).filter_by(clinic_id=clinic_id).first()
    if not p:
        p = ClinicPolicy(clinic_id=clinic_id)
        db.add(p)
        db.commit()
        db.refresh(p)
    return p


def update_policy(db: Session, clinic_id: str, data: dict) -> ClinicPolicy:
    p = get_policy(db, clinic_id)
    for k, v in data.items():
        if v is not None:
            setattr(p, k, v)
    db.commit()
    db.refresh(p)
    return p


# ---------- services & prices ----------

def list_services(db: Session, clinic_id: str, active_only: bool = True) -> list[Service]:
    q = db.query(Service).filter_by(clinic_id=clinic_id)
    if active_only:
        q = q.filter_by(is_active=True)
    return q.order_by(Service.name).all()


def get_service(db: Session, clinic_id: str, service_id: str) -> Service:
    svc = db.get(Service, service_id)
    if not svc or svc.clinic_id != clinic_id:
        raise NotFound("Service")
    return svc


def create_service(db: Session, clinic_id: str, data: dict) -> Service:
    svc = Service(clinic_id=clinic_id, **data)
    db.add(svc)
    db.commit()
    db.refresh(svc)
    return svc


def update_service(db: Session, clinic_id: str, service_id: str, data: dict) -> Service:
    svc = get_service(db, clinic_id, service_id)
    for k, v in data.items():
        if v is not None:
            setattr(svc, k, v)
    db.commit()
    db.refresh(svc)
    return svc


def set_price(db: Session, clinic_id: str, service_id: str,
              amount: int, note: str | None = None) -> ServicePrice:
    """New verified price: the previous current price is archived."""
    get_service(db, clinic_id, service_id)
    if amount < 0:
        raise ValidationFailed("Price cannot be negative")
    db.query(ServicePrice).filter_by(
        service_id=service_id, clinic_id=clinic_id, is_current=True).update({"is_current": False})
    p = ServicePrice(clinic_id=clinic_id, service_id=service_id, amount=amount,
                     effective_from=datetime.now(timezone.utc), is_current=True, note=note)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


def get_current_price(db: Session, clinic_id: str, service_id: str) -> ServicePrice:
    p = db.query(ServicePrice).filter_by(
        service_id=service_id, clinic_id=clinic_id, is_current=True).order_by(
        ServicePrice.effective_from.desc()).first()
    if not p:
        raise NotFound("Verified price for this service")
    return p


def price_amount(db: Session, clinic_id: str, service_id: str) -> int:
    """Single sanctioned entry point for 'what does this service cost'."""
    return get_current_price(db, clinic_id, service_id).amount


# ---------- specialists ----------

def list_specialists(db: Session, clinic_id: str) -> list[Specialist]:
    return db.query(Specialist).filter_by(clinic_id=clinic_id).order_by(Specialist.full_name).all()


def get_specialist(db: Session, clinic_id: str, specialist_id: str) -> Specialist:
    s = db.get(Specialist, specialist_id)
    if not s or s.clinic_id != clinic_id:
        raise NotFound("Specialist")
    return s


def create_specialist(db: Session, clinic_id: str, data: dict) -> Specialist:
    s = Specialist(clinic_id=clinic_id, **data)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


def assign_service(db: Session, clinic_id: str, specialist_id: str, service_id: str,
                   branch_id: str | None = None) -> SpecialistService:
    get_specialist(db, clinic_id, specialist_id)
    get_service(db, clinic_id, service_id)
    row = SpecialistService(clinic_id=clinic_id, specialist_id=specialist_id,
                            service_id=service_id, branch_id=branch_id)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def specialist_service_ids(db: Session, clinic_id: str, specialist_id: str) -> set[str]:
    rows = db.query(SpecialistService).filter_by(
        clinic_id=clinic_id, specialist_id=specialist_id).all()
    return {r.service_id for r in rows}


def service_specialist_ids(db: Session, clinic_id: str, service_id: str) -> set[str]:
    rows = db.query(SpecialistService).filter_by(
        clinic_id=clinic_id, service_id=service_id).all()
    return {r.specialist_id for r in rows}


# ---------- schedules & time off ----------

def set_schedule(db: Session, clinic_id: str, data: dict) -> WorkSchedule:
    s = WorkSchedule(clinic_id=clinic_id, **data)
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


def list_schedules(db: Session, clinic_id: str, specialist_id: str | None = None) -> list[WorkSchedule]:
    q = db.query(WorkSchedule).filter_by(clinic_id=clinic_id, is_active=True)
    if specialist_id:
        q = q.filter_by(specialist_id=specialist_id)
    return q.all()


def add_time_off(db: Session, clinic_id: str, data: dict) -> TimeOff:
    t = TimeOff(clinic_id=clinic_id, **data)
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


def list_time_off(db: Session, clinic_id: str, specialist_id: str | None = None,
                  in_range: tuple[datetime, datetime] | None = None) -> list[TimeOff]:
    q = db.query(TimeOff).filter_by(clinic_id=clinic_id)
    if specialist_id:
        q = q.filter_by(specialist_id=specialist_id)
    if in_range:
        start, end = in_range
        q = q.filter(TimeOff.start_at < end, TimeOff.end_at > start)
    return q.all()


# ---------- business rules ----------

def deposit_for(db: Session, clinic_id: str, service_id: str) -> int:
    """Deposit amount for a service: service override, else clinic policy default."""
    svc = get_service(db, clinic_id, service_id)
    if svc.deposit_amount:
        return svc.deposit_amount
    p = get_policy(db, clinic_id)
    return p.deposit_default_amount if p.deposit_required else 0


def cancel_penalty_percent(db: Session, clinic_id: str) -> int:
    return get_policy(db, clinic_id).cancel_penalty_percent


def active_appointment_states() -> list[str]:
    return [AppointmentStatus.TEMP, AppointmentStatus.CONFIRMED]
