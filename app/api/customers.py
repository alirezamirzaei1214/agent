"""Customer records (front desk / manager)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.customer import CustomerIn
from app.services import customer_service

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("")
def search_customers(q: str | None = None, page: int = 1, size: int = 20,
                     user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = customer_service.search(db, user.clinic_id, q,
                                           offset=(page - 1) * size, limit=size)
    return {"total": total, "page": page, "size": size,
            "items": [{"id": c.id, "full_name": c.full_name, "phone": c.phone,
                       "communication_consent": c.communication_consent,
                       "tags": c.tags} for c in items]}


@router.post("")
def create_customer(body: CustomerIn, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    c = customer_service.get_or_create(db, user.clinic_id, body.phone,
                                       body.full_name, channel="panel")
    customer_service.update_customer(db, user.clinic_id, c.id,
                                     {"notes": body.notes, "birth_date": body.birth_date})
    return {"id": c.id, "full_name": c.full_name, "phone": c.phone}


@router.get("/{customer_id}")
def get_customer(customer_id: str, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    c = customer_service.get_customer(db, user.clinic_id, customer_id)
    return {"id": c.id, "full_name": c.full_name, "phone": c.phone, "email": c.email,
            "telegram_id": c.telegram_id, "communication_consent": c.communication_consent,
            "tags": c.tags, "notes": c.notes, "is_blocked": c.is_blocked}


@router.put("/{customer_id}")
def update_customer(customer_id: str, body: CustomerIn,
                    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = customer_service.update_customer(db, user.clinic_id, customer_id, body.model_dump())
    return {"id": c.id}


@router.post("/{customer_id}/consent")
def set_consent(customer_id: str, granted: bool, channel: str = "panel",
                user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = customer_service.set_consent(db, user.clinic_id, customer_id, granted, channel)
    return {"communication_consent": c.communication_consent}
