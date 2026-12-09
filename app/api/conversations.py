"""Conversations and handoff tickets (operator / reception)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.conversation import Conversation, Message
from app.models.user import User
from app.schemas.chat import HandoffDecisionIn
from app.services import handoff_service

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("")
def list_conversations(status: str | None = None, page: int = 1, size: int = 20,
                       user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(Conversation).filter_by(clinic_id=user.clinic_id)
    if status:
        q = q.filter_by(status=status)
    total = q.count()
    items = q.order_by(Conversation.created_at.desc()).offset((page-1)*size).limit(size).all()
    return {"total": total, "items": [
        {"id": c.id, "channel": c.channel, "status": c.status, "intent": c.intent,
         "customer_id": c.customer_id, "created_at": c.created_at.isoformat()}
        for c in items]}


@router.get("/{conversation_id}")
def get_conversation(conversation_id: str, user: User = Depends(get_current_user),
                     db: Session = Depends(get_db)):
    c = db.get(Conversation, conversation_id)
    if not c or c.clinic_id != user.clinic_id:
        from app.core.errors import NotFound
        raise NotFound("Conversation")
    msgs = db.query(Message).filter_by(conversation_id=c.id).order_by(Message.created_at).all()
    return {"id": c.id, "channel": c.channel, "status": c.status, "intent": c.intent,
            "customer_id": c.customer_id,
            "messages": [{"direction": m.direction, "sender": m.sender, "body": m.body,
                          "created_at": m.created_at.isoformat()} for m in msgs]}


# ---------- handoff tickets ----------

@router.get("/handoffs/list")
def list_handoffs(status: str | None = None, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    items, total = handoff_service.list_tickets(db, user.clinic_id, status)
    return {"total": total, "items": [
        {"id": t.id, "reason": t.reason, "summary": t.summary, "status": t.status,
         "assigned_to": t.assigned_to, "conversation_id": t.conversation_id}
        for t in items]}


@router.post("/handoffs/{ticket_id}/assign")
def assign_handoff(ticket_id: str, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    t = handoff_service.assign(db, user.clinic_id, ticket_id, user.username)
    return {"id": t.id, "status": t.status, "assigned_to": t.assigned_to}


@router.post("/handoffs/{ticket_id}/resolve")
def resolve_handoff(ticket_id: str, body: HandoffDecisionIn,
                    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    t = handoff_service.resolve(db, user.clinic_id, ticket_id, body.note or "")
    return {"id": t.id, "status": t.status}
