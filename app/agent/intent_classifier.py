"""Detects intent: info, book, cancel, payment, complaint, emergency, handoff.
Keyword-based first (fast, free, deterministic); LLM refinement comes via orchestrator."""
from app.core.constants import Intent

BOOK_WORDS = ["book", "appointment", "reserve", "schedule", "slot", "available",
              "booking", "visit"]
CANCEL_WORDS = ["cancel", "reschedule", "move my", "change my appointment",
                "postpone", "rearrange"]
PAY_WORDS = ["pay", "payment", "deposit", "invoice", "receipt", "card", "transfer",
             "how much do i owe"]
URGENT_WORDS = ["emergency", "urgent", "bleeding", "burn", "severe pain", "anaphylaxis",
                "swelling badly", "can't breathe", "ambulance"]
COMPLAINT_WORDS = ["complain", "complaint", "refund", "unhappy", "terrible", "worst",
                   "never came back", "damage"]
PRICE_WORDS = ["price", "cost", "how much", "expensive", "fee", "quote"]
INFO_WORDS = ["hours", "open", "where", "parking", "do you offer", "what is",
              "who is", "policy", "aftercare"]


def classify(text: str) -> str:
    t = (text or "").lower()
    if any(w in t for w in URGENT_WORDS):
        return Intent.EMERGENCY
    if any(w in t for w in COMPLAINT_WORDS):
        return Intent.COMPLAINT
    if any(w in t for w in CANCEL_WORDS):
        return Intent.CANCEL
    if any(w in t for w in BOOK_WORDS):
        return Intent.BOOK
    if any(w in t for w in PAY_WORDS):
        return Intent.PAYMENT
    if any(w in t for w in PRICE_WORDS):
        return Intent.INFO  # price questions are info answered from tools only
    if any(w in t for w in INFO_WORDS):
        return Intent.INFO
    return Intent.INFO
