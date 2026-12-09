"""Payment tools: deposit amount, record a receipt, check payment status.
A recorded receipt stays PENDING — verification is gateway/human only."""
from app.services import clinic_service, payment_service


def get_deposit_amount(db, clinic_id, service_name: str):
    rows = clinic_service.list_services(db, clinic_id)
    svc = next((s for s in rows if service_name.lower() in s.name.lower()), None)
    if not svc:
        return {"found": False, "message": "No such service"}
    amount = clinic_service.deposit_for(db, clinic_id, svc.id)
    return {"found": True, "service": svc.name, "deposit_amount": amount}


def record_receipt(db, clinic_id, appointment_id: str, amount: int,
                   receipt_image_url: str | None = None):
    """Customer sent a receipt image: recorded as PENDING, never auto-verified."""
    p = payment_service.record_payment(db, clinic_id, appointment_id, amount,
                                       method="receipt_image",
                                       receipt_image_url=receipt_image_url)
    return {"payment_id": p.id, "status": p.status,
            "message": "Our team will verify your receipt shortly"}


def check_payment_status(db, clinic_id, payment_id: str):
    p = payment_service.get_payment(db, clinic_id, payment_id)
    return {"payment_id": p.id, "status": p.status, "amount": p.amount}


SCHEMAS = [
    {"name": "get_deposit_amount", "description": "Deposit required for a service",
     "parameters": {"type": "object", "properties": {
         "service_name": {"type": "string"}}, "required": ["service_name"]}},
    {"name": "record_receipt", "description": "Record a customer's payment receipt (stays pending until staff verifies)",
     "parameters": {"type": "object", "properties": {
         "appointment_id": {"type": "string"}, "amount": {"type": "integer"},
         "receipt_image_url": {"type": "string"}},
         "required": ["appointment_id", "amount"]}},
    {"name": "check_payment_status", "description": "Check whether a payment has been verified",
     "parameters": {"type": "object", "properties": {
         "payment_id": {"type": "string"}}, "required": ["payment_id"]}},
]

FUNCS = {"get_deposit_amount": get_deposit_amount, "record_receipt": record_receipt,
         "check_payment_status": check_payment_status}


def register(reg):
    for name, schema in zip([s["name"] for s in SCHEMAS], SCHEMAS):
        reg.register(name, schema, FUNCS[name])
