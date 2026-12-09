"""Prevent duplicate processing of the same message/webhook."""
from sqlalchemy.orm import Session

from app.models.system import ProcessedEvent


def already_processed(db: Session, event_key: str) -> bool:
    return db.query(ProcessedEvent).filter_by(event_key=event_key).first() is not None


def mark_processed(db: Session, event_key: str, event_type: str, result: str | None = None) -> None:
    db.add(ProcessedEvent(event_key=event_key, event_type=event_type, result=result))
    db.commit()
