"""Advisor agent: answers the manager's question using advisor tools ONLY.
Same rules as the customer agent: no invented numbers, states confidence,
escalates to 'not enough data' honestly."""
from sqlalchemy.orm import Session

from app.growth.advisor import tools as advisor_tools


def answer(db: Session, clinic_id: str, question: str) -> dict:
    q = (question or "").lower()

    if any(w in q for w in ["service", "trend", "popular", "top"]):
        result = advisor_tools.service_trends(db, clinic_id)
    elif any(w in q for w in ["channel", "source", "where do customers"]):
        result = advisor_tools.best_channel(db, clinic_id)
    elif any(w in q for w in ["lead", "follow up", "follow-up", "unconverted"]):
        result = advisor_tools.unconverted_leads(db, clinic_id)
    elif any(w in q for w in ["quiet", "empty", "slow hours", "occupancy"]):
        result = advisor_tools.quiet_slots(db, clinic_id)
    else:
        return {"answer": "I can analyse: service trends, best channel, "
                          "unconverted leads, and quiet time slots. Ask me one of those.",
                "confidence": "none", "evidence": None}

    if not result.get("finding"):
        return {"answer": result.get("message", "Not enough data to answer."),
                "confidence": "none", "evidence": result.get("evidence")}
    finding = result["finding"]
    if isinstance(finding, dict) and "all" in finding:
        body = "; ".join(f"{ch}: {c} bookings" for ch, c in finding["all"].items())
        answer = f"Best channel is '{finding['channel']}'. Breakdown: {body}."
    elif isinstance(finding, list):
        body = ", ".join(f"{f.get('service')}: {f.get('confirmed_bookings', f.get('count', ''))}"
                         for f in finding)
        answer = f"Top services: {body}."
    else:
        answer = f"Finding: {finding}. {result.get('message', '')}"
    return {"answer": answer, "confidence": result.get("confidence"),
            "evidence": result.get("evidence")}
