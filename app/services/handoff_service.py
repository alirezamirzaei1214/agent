"""Human handoff: the agent escalates what it must not answer itself."""
from sqlalchemy.orm import Session

from app.core.constants import HandoffStatus
from app.core.errors import NotFound, ValidationFailed
from app.models.conversation import HandoffTicket


def open_ticket(db: Session, clinic_id: str, conversation_id: str,
                reason: str, summary: str | None = None,
                customer_id: str | None = None) -> HandoffTicket:
    t = HandoffTicket(clinic_id=clinic_id, conversation_id=conversation_id,
                      customer_id=customer_id, reason=reason, summary=summary,
                      status=HandoffStatus.OPEN)
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


def get_ticket(db: Session, clinic_id: str, ticket_id: str) -> HandoffTicket:
    t = db.get(HandoffTicket, ticket_id)
    if not t or t.clinic_id != clinic_id:
        raise NotFound("Handoff ticket")
    return t


def list_tickets(db: Session, clinic_id: str, status: str | None = None,
                 offset: int = 0, limit: int = 50) -> tuple[list[HandoffTicket], int]:
    q = db.query(HandoffTicket).filter_by(clinic_id=clinic_id)
    if status:
        q = q.filter_by(status=status)
    total = q.count()
    return q.order_by(HandoffTicket.created_at.desc()).offset(offset).limit(limit).all(), total


def assign(db: Session, clinic_id: str, ticket_id: str, username: str) -> HandoffTicket:
    t = get_ticket(db, clinic_id, ticket_id)
    t.assigned_to = username
    t.status = HandoffStatus.IN_PROGRESS
    db.commit()
    db.refresh(t)
    return t


def resolve(db: Session, clinic_id: str, ticket_id: str, note: str) -> HandoffTicket:
    t = get_ticket(db, clinic_id, ticket_id)
    if not note:
        raise ValidationFailed("A resolution note is required")
    t.status = HandoffStatus.RESOLVED
    t.resolved_note = note[:1000]
    db.commit()
    db.refresh(t)
    return t
