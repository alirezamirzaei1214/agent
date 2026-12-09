"""Verified FAQ entries — the only source the agent may answer from."""
from sqlalchemy.orm import Session

from app.core.errors import NotFound
from app.models.knowledge import KnowledgeEntry


def list_entries(db: Session, clinic_id: str, category: str | None = None,
                 active_only: bool = False) -> list[KnowledgeEntry]:
    q = db.query(KnowledgeEntry).filter_by(clinic_id=clinic_id)
    if category:
        q = q.filter_by(category=category)
    if active_only:
        q = q.filter_by(is_active=True)
    return q.order_by(KnowledgeEntry.created_at.desc()).all()


def get_entry(db: Session, clinic_id: str, entry_id: str) -> KnowledgeEntry:
    e = db.get(KnowledgeEntry, entry_id)
    if not e or e.clinic_id != clinic_id:
        raise NotFound("Knowledge entry")
    return e


def create_entry(db: Session, clinic_id: str, data: dict,
                 verified_by: str | None = None) -> KnowledgeEntry:
    e = KnowledgeEntry(clinic_id=clinic_id, verified_by=verified_by, **data)
    db.add(e)
    db.commit()
    db.refresh(e)
    return e


def update_entry(db: Session, clinic_id: str, entry_id: str, data: dict) -> KnowledgeEntry:
    e = get_entry(db, clinic_id, entry_id)
    for k, v in data.items():
        if v is not None:
            setattr(e, k, v)
    db.commit()
    db.refresh(e)
    return e


def delete_entry(db: Session, clinic_id: str, entry_id: str) -> None:
    e = get_entry(db, clinic_id, entry_id)
    db.delete(e)
    db.commit()


def search(db: Session, clinic_id: str, question: str) -> list[KnowledgeEntry]:
    """Keyword overlap search; the agent uses this plus RAG later."""
    words = [w for w in question.lower().split() if len(w) > 2]
    entries = list_entries(db, clinic_id, active_only=True)
    scored = []
    for e in entries:
        hay = " ".join(filter(None, [e.question, e.keywords, e.category])).lower()
        score = sum(1 for w in words if w in hay)
        if score:
            scored.append((score, e))
    scored.sort(key=lambda x: -x[0])
    return [e for _, e in scored[:3]]
