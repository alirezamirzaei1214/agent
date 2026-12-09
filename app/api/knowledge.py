"""Verified FAQ management (manager / operator)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import User
from app.schemas.chat import KnowledgeIn
from app.services import knowledge_service

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.get("")
def list_entries(category: str | None = None, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    rows = knowledge_service.list_entries(db, user.clinic_id, category)
    return [{"id": e.id, "question": e.question, "answer": e.answer,
             "category": e.category, "is_active": e.is_active} for e in rows]


@router.post("")
def create_entry(body: KnowledgeIn, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    e = knowledge_service.create_entry(db, user.clinic_id, body.model_dump(),
                                       verified_by=user.username)
    return {"id": e.id}


@router.put("/{entry_id}")
def update_entry(entry_id: str, body: KnowledgeIn, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    e = knowledge_service.update_entry(db, user.clinic_id, entry_id, body.model_dump())
    return {"id": e.id}


@router.delete("/{entry_id}")
def delete_entry(entry_id: str,
                 user: User = Depends(require_roles("owner", "manager")),
                 db: Session = Depends(get_db)):
    knowledge_service.delete_entry(db, user.clinic_id, entry_id)
    return {"ok": True}
