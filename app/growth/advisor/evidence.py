"""Evidence wrapper: every advisor claim carries data source + confidence."""
from sqlalchemy.orm import Session

from app.growth.advisor.advisor_agent import answer as _answer


def with_evidence(db: Session, clinic_id: str, question: str) -> dict:
    r = _answer(db, clinic_id, question)
    return {"question": question, "answer": r["answer"],
            "confidence": r.get("confidence", "none"),
            "evidence": r.get("evidence"),
            "data_source": "read-only growth gateway (bookings, payments, leads)",
            "disclaimer": ("Estimates only — margin claims require real cost data."
                           if "margin" in (question or "").lower() else None)}
