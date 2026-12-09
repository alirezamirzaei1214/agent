"""Payment gateway adapter — MOCK for now; real provider (Stripe etc.) in Part 4/5."""
import uuid


def create_payment_intent(amount: int, reference: str) -> dict:
    """Mock: returns a fake checkout URL and intent id."""
    intent_id = f"mock_{uuid.uuid4().hex[:12]}"
    return {"intent_id": intent_id, "amount": amount,
            "checkout_url": f"https://pay.example.com/checkout/{intent_id}?ref={reference}"}


def inquiry(intent_id: str) -> dict:
    """Mock inquiry: treats every mock intent as paid. Real gateway does a server-side check."""
    if not intent_id or not intent_id.startswith("mock_"):
        return {"found": False, "status": "unknown"}
    return {"found": True, "status": "paid", "gateway_ref": intent_id}
