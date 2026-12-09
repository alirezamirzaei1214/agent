"""Clinic, services, prices, specialists, schedules (owner/manager)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import User
from app.schemas.clinic import (BranchIn, ClinicIn, PolicyIn, ServiceIn,
                                ServicePriceIn, SpecialistIn, WorkScheduleIn)
from app.services import clinic_service

router = APIRouter(prefix="/clinic", tags=["clinic"])


@router.get("")
def get_clinic(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = clinic_service.get_clinic(db, user.clinic_id)
    return {"id": c.id, "name": c.name, "phone": c.phone, "address": c.address}


@router.put("")
def update_clinic(body: ClinicIn, user: User = Depends(require_roles("owner", "manager")),
                  db: Session = Depends(get_db)):
    c = clinic_service.update_clinic(db, user.clinic_id, body.model_dump())
    return {"id": c.id, "name": c.name}


@router.get("/policy")
def get_policy(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    p = clinic_service.get_policy(db, user.clinic_id)
    return {"deposit_required": p.deposit_required, "deposit_default_amount": p.deposit_default_amount,
            "cancel_free_until_hours": p.cancel_free_until_hours,
            "cancel_penalty_percent": p.cancel_penalty_percent,
            "reschedule_until_hours": p.reschedule_until_hours, "rules_text": p.rules_text}


@router.put("/policy")
def update_policy(body: PolicyIn, user: User = Depends(require_roles("owner", "manager")),
                  db: Session = Depends(get_db)):
    p = clinic_service.update_policy(db, user.clinic_id, body.model_dump())
    return {"ok": True}


@router.get("/services")
def list_services(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [{"id": s.id, "name": s.name, "category": s.category,
             "duration_minutes": s.duration_minutes, "buffer_minutes": s.buffer_minutes,
             "deposit_amount": s.deposit_amount, "requires_room": s.requires_room,
             "is_active": s.is_active}
            for s in clinic_service.list_services(db, user.clinic_id)]


@router.post("/services")
def create_service(body: ServiceIn, user: User = Depends(require_roles("owner", "manager")),
                   db: Session = Depends(get_db)):
    s = clinic_service.create_service(db, user.clinic_id, body.model_dump())
    return {"id": s.id, "name": s.name}


@router.put("/services/{service_id}")
def update_service(service_id: str, body: ServiceIn,
                   user: User = Depends(require_roles("owner", "manager")),
                   db: Session = Depends(get_db)):
    s = clinic_service.update_service(db, user.clinic_id, service_id, body.model_dump())
    return {"id": s.id, "name": s.name}


@router.post("/services/{service_id}/price")
def set_price(service_id: str, body: ServicePriceIn,
              user: User = Depends(require_roles("owner", "manager")),
              db: Session = Depends(get_db)):
    p = clinic_service.set_price(db, user.clinic_id, service_id, body.amount, body.note)
    return {"id": p.id, "amount": p.amount, "is_current": p.is_current}


@router.get("/services/{service_id}/price")
def get_price(service_id: str, user: User = Depends(get_current_user),
              db: Session = Depends(get_db)):
    p = clinic_service.get_current_price(db, user.clinic_id, service_id)
    return {"amount": p.amount, "effective_from": p.effective_from.isoformat()}


@router.get("/specialists")
def list_specialists(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [{"id": s.id, "full_name": s.full_name, "title": s.title, "is_active": s.is_active}
            for s in clinic_service.list_specialists(db, user.clinic_id)]


@router.post("/specialists")
def create_specialist(body: SpecialistIn,
                      user: User = Depends(require_roles("owner", "manager")),
                      db: Session = Depends(get_db)):
    s = clinic_service.create_specialist(db, user.clinic_id, body.model_dump())
    return {"id": s.id, "full_name": s.full_name}


@router.post("/specialists/{specialist_id}/services/{service_id}")
def assign_service(specialist_id: str, service_id: str,
                   user: User = Depends(require_roles("owner", "manager")),
                   db: Session = Depends(get_db)):
    row = clinic_service.assign_service(db, user.clinic_id, specialist_id, service_id)
    return {"ok": True}


@router.post("/schedules")
def set_schedule(body: WorkScheduleIn,
                 user: User = Depends(require_roles("owner", "manager")),
                 db: Session = Depends(get_db)):
    import time as _time
    data = body.model_dump()
    data["start_time"] = _time.fromisoformat(data["start_time"])
    data["end_time"] = _time.fromisoformat(data["end_time"])
    if data.get("break_start"):
        data["break_start"] = _time.fromisoformat(data["break_start"])
    if data.get("break_end"):
        data["break_end"] = _time.fromisoformat(data["break_end"])
    s = clinic_service.set_schedule(db, user.clinic_id, data)
    return {"id": s.id}


@router.get("/branches")
def list_branches(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [{"id": b.id, "name": b.name} for b in clinic_service.list_branches(db, user.clinic_id)]


@router.post("/branches")
def create_branch(body: BranchIn, user: User = Depends(require_roles("owner", "manager")),
                  db: Session = Depends(get_db)):
    b = clinic_service.create_branch(db, user.clinic_id, body.model_dump())
    return {"id": b.id, "name": b.name}
