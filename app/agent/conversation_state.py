"""Conversation memory + step-by-step booking data collection.
State is persisted in conversations.state_data (JSON string)."""
import json

from sqlalchemy.orm import Session

from app.models.conversation import Conversation

BOOKING_STEPS = ["service", "specialist", "date", "time", "phone", "name", "confirm"]


def load_state(conversation: Conversation) -> dict:
    try:
        return json.loads(conversation.state_data or "{}")
    except Exception:
        return {}


def save_state(db: Session, conversation: Conversation, state: dict) -> None:
    conversation.state_data = json.dumps(state, ensure_ascii=False)
    db.commit()


def next_missing_field(state: dict) -> str | None:
    for f in BOOKING_STEPS:
        if f == "confirm":
            continue
        if not state.get(f):
            return f
    return "confirm"
