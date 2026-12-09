"""Booking tools: free slots, temp booking, confirm status, cancel, waitlist.
All rules (double-booking, expiry, deposit) live in Part-2 services."""
from datetime import datetime, timedelta, timezone

from app.services import booking_service, calendar_service, clinic_service, customer_service


def get_free_slots(db, clinic_id, service_name: str, days_ahead: int = 7,
                   specialist_name: str | None = None):
    rows = clinic_service.list_services(db, clinic_id)
    svc = next((s for s in rows if service_name.lower() in s.name.lower()), None)
    if not svc:
        return {"found": False, "message": "No such service"}
    specs = clinic_service.list_specialists(db, clinic_id)
    spec = None
    if specialist_name and specialist_name.lower() != "any":
        spec = next((s for s in specs if specialist_name.lower() in s.full_name.lower()), None)
        if not spec:
            return {"found": False, "message": "No such specialist"}
    now = datetime.now(timezone.utc)
    # sqlite stores naive datetimes; free_slots compares directly, so pass naive UTC
    slots = calendar_service.free_slots(db, clinic_id, svc.id,
                                        now.replace(tzinfo=None),
                                        (now + timedelta(days=days_ahead)).replace(tzinfo=None),
                                        spec.id if spec else None)
    return {"count": len(slots),
            "slots": slots[:10],  # keep context small
            "service_id": svc.id, "service_name": svc.name}


def create_temp_booking(db, clinic_id, customer_phone: str, service_id: str,
                        specialist_id: str, start_at: str, customer_name: str | None = None):
    cust = customer_service.get_or_create(db, clinic_id, customer_phone,
                                          customer_name, channel="agent")
    a = booking_service.create_temp_booking(
        db, clinic_id, cust.id, service_id, specialist_id,
        datetime.fromisoformat(start_at), source_channel="agent", created_by="agent")
    deposit = clinic_service.deposit_for(db, clinic_id, service_id)
    return {"appointment_id": a.id, "status": a.status,
            "start_at": a.start_at.isoformat(), "deposit_amount": a.deposit_amount,
            "expires_at": a.expires_at.isoformat() if a.expires_at else None}


def get_booking_status(db, clinic_id, appointment_id: str):
    a = booking_service.get_booking(db, clinic_id, appointment_id)
    return {"appointment_id": a.id, "status": a.status,
            "start_at": a.start_at.isoformat(), "deposit_amount": a.deposit_amount,
            "price_amount": a.price_amount}


def cancel_booking(db, clinic_id, appointment_id: str, reason: str = "cancelled by customer"):
    a = booking_service.cancel_booking(db, clinic_id, appointment_id, reason,
                                       cancelled_by="agent")
    return {"appointment_id": a.id, "status": a.status}


def join_waitlist(db, clinic_id, customer_phone: str, service_name: str | None = None,
                  note: str | None = None):
    cust = customer_service.get_or_create(db, clinic_id, customer_phone, channel="agent")
    svc_id = None
    if service_name:
        rows = clinic_service.list_services(db, clinic_id)
        svc = next((s for s in rows if service_name.lower() in s.name.lower()), None)
        svc_id = svc.id if svc else None
    w = booking_service.add_to_waitlist(db, clinic_id, cust.id, svc_id, note=note)
    return {"waitlist_id": w.id, "status": w.status}


SCHEMAS = [
    {"name": "get_free_slots", "description": "Show genuinely free appointment slots for a service",
     "parameters": {"type": "object", "properties": {
         "service_name": {"type": "string"},
         "days_ahead": {"type": "integer", "default": 7},
         "specialist_name": {"type": "string", "description": 'name or "any"'}},
         "required": ["service_name"]}},
    {"name": "create_temp_booking", "description": "Hold a slot temporarily (not final until deposit verified)",
     "parameters": {"type": "object", "properties": {
         "customer_phone": {"type": "string"}, "customer_name": {"type": "string"},
         "service_id": {"type": "string"}, "specialist_id": {"type": "string"},
         "start_at": {"type": "string", "description": "ISO datetime from get_free_slots"}},
         "required": ["customer_phone", "service_id", "specialist_id", "start_at"]}},
    {"name": "get_booking_status", "description": "Check status of an existing booking",
     "parameters": {"type": "object", "properties": {
         "appointment_id": {"type": "string"}}, "required": ["appointment_id"]}},
    {"name": "cancel_booking", "description": "Cancel a booking",
     "parameters": {"type": "object", "properties": {
         "appointment_id": {"type": "string"}, "reason": {"type": "string"}},
         "required": ["appointment_id"]}},
    {"name": "join_waitlist", "description": "Add customer to waitlist for a freed slot",
     "parameters": {"type": "object", "properties": {
         "customer_phone": {"type": "string"}, "service_name": {"type": "string"},
         "note": {"type": "string"}}, "required": ["customer_phone"]}},
]

FUNCS = {"get_free_slots": get_free_slots, "create_temp_booking": create_temp_booking,
         "get_booking_status": get_booking_status, "cancel_booking": cancel_booking,
         "join_waitlist": join_waitlist}


def register(reg):
    for name, schema in zip([s["name"] for s in SCHEMAS], SCHEMAS):
        reg.register(name, schema, FUNCS[name])
