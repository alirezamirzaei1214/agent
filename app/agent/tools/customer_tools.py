"""Customer tools: find or create the customer (one record per phone)."""
from app.services import customer_service


def find_customer(db, clinic_id, phone: str):
    c = customer_service.find_by_phone(db, clinic_id, phone)
    if not c:
        return {"found": False}
    return {"found": True, "customer_id": c.id, "full_name": c.full_name,
            "consent": c.communication_consent}


def update_consent(db, clinic_id, phone: str, granted: bool):
    """Consent is captured through the agent channel; logged with source."""
    c = customer_service.get_or_create(db, clinic_id, phone, channel="agent")
    c2 = customer_service.set_consent(db, clinic_id, c.id, granted,
                                      channel="agent", source_text="captured in chat")
    return {"customer_id": c2.id, "consent": c2.communication_consent}


SCHEMAS = [
    {"name": "find_customer", "description": "Look up a customer by phone number",
     "parameters": {"type": "object", "properties": {
         "phone": {"type": "string"}}, "required": ["phone"]}},
    {"name": "update_consent", "description": "Record marketing/communication consent (yes/no)",
     "parameters": {"type": "object", "properties": {
         "phone": {"type": "string"}, "granted": {"type": "boolean"}},
         "required": ["phone", "granted"]}},
]

FUNCS = {"find_customer": find_customer, "update_consent": update_consent}


def register(reg):
    for name, schema in zip([s["name"] for s in SCHEMAS], SCHEMAS):
        reg.register(name, schema, FUNCS[name])
