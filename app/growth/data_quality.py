"""Every growth feature states its confidence. No guessing with thin data."""
from sqlalchemy.orm import Session


def assess(min_bookings: int, bookings: int, min_customers: int = 0,
           customers: int = 0, min_costs: bool = False, costs_present: bool = True) -> dict:
    issues = []
    if bookings < min_bookings:
        issues.append(f"needs at least {min_bookings} bookings in period (has {bookings})")
    if customers < min_customers:
        issues.append(f"needs at least {min_customers} customers (has {customers})")
    if min_costs and not costs_present:
        issues.append("needs real cost entries — profit cannot be stated without them")
    if issues:
        return {"sufficient": False, "confidence": "none", "issues": issues}
    if bookings >= min_bookings * 4:
        return {"sufficient": True, "confidence": "high", "issues": []}
    return {"sufficient": True, "confidence": "medium", "issues": []}
