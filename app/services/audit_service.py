"""Audit trail: every sensitive change is recorded with actor, diff and reason."""
from sqlalchemy.orm import Session

from app.models.system import AuditLog


def log_change(db: Session, clinic_id: str, actor: str, action: str,
               entity_type: str, entity_id: str,
               before: dict | None = None, after: dict | None = None,
               reason: str | None = None, ip: str | None = None) -> AuditLog:
    entry = AuditLog(clinic_id=clinic_id, actor=actor, action=action,
                     entity_type=entity_type, entity_id=entity_id,
                     before=before, after=after, reason=reason, ip=ip)
    db.add(entry)
    db.commit()
    return entry


def list_changes(db: Session, clinic_id: str, entity_type: str | None = None,
                 entity_id: str | None = None, offset: int = 0, limit: int = 50):
    q = db.query(AuditLog).filter_by(clinic_id=clinic_id)
    if entity_type:
        q = q.filter_by(entity_type=entity_type)
    if entity_id:
        q = q.filter_by(entity_id=entity_id)
    total = q.count()
    return q.order_by(AuditLog.created_at.desc()).offset(offset).limit(limit).all(), total
