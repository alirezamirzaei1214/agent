"""Operational reports."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import User
from app.services import audit_service, report_service

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/today")
def today(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return report_service.today_snapshot(db, user.clinic_id)


@router.get("/weekly")
def weekly(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return report_service.weekly_summary(db, user.clinic_id)


@router.get("/audit")
def audit(entity_type: str | None = None, page: int = 1, size: int = 20,
          user: User = Depends(require_roles("owner", "manager")),
          db: Session = Depends(get_db)):
    items, total = audit_service.list_changes(db, user.clinic_id, entity_type,
                                              None, offset=(page-1)*size, limit=size)
    return {"total": total, "items": [
        {"actor": a.actor, "action": a.action, "entity_type": a.entity_type,
         "entity_id": a.entity_id, "reason": a.reason, "created_at": a.created_at.isoformat()}
        for a in items]}
