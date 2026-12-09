"""Read-only info tools: services, THE sanctioned prices, hours, policies, FAQ."""
from app.services import clinic_service, knowledge_service


def list_services(db, clinic_id, category: str | None = None):
    rows = clinic_service.list_services(db, clinic_id)
    out = []
    for s in rows:
        if category and category.lower() not in (s.category or "").lower():
            continue
        try:
            price = clinic_service.price_amount(db, clinic_id, s.id)
        except Exception:
            price = None
        out.append({"id": s.id, "name": s.name, "category": s.category,
                    "duration_minutes": s.duration_minutes, "price": price})
    return out


def get_price(db, clinic_id, service_name: str):
    """Only verified current prices are ever returned."""
    rows = clinic_service.list_services(db, clinic_id)
    match = next((s for s in rows if service_name.lower() in s.name.lower()), None)
    if not match:
        return {"found": False, "message": "No such service; offer the service list"}
    price = clinic_service.price_amount(db, clinic_id, match.id)
    return {"found": True, "service": match.name, "price": price,
            "duration_minutes": match.duration_minutes}


def get_policies(db, clinic_id):
    p = clinic_service.get_policy(db, clinic_id)
    return {"cancel_free_until_hours": p.cancel_free_until_hours,
            "cancel_penalty_percent": p.cancel_penalty_percent,
            "reschedule_until_hours": p.reschedule_until_hours,
            "deposit_required": p.deposit_required,
            "deposit_default_amount": p.deposit_default_amount,
            "rules_text": p.rules_text}


def search_faq(db, clinic_id, question: str):
    rows = knowledge_service.search(db, clinic_id, question)
    return [{"question": e.question, "answer": e.answer} for e in rows]


SCHEMAS = [
    {"name": "list_services", "description": "List clinic services with duration and verified price",
     "parameters": {"type": "object", "properties": {
         "category": {"type": "string", "description": "optional filter"}}}},
    {"name": "get_price", "description": "Get the ONLY sanctioned price of a service by name",
     "parameters": {"type": "object", "properties": {
         "service_name": {"type": "string"}}, "required": ["service_name"]}},
    {"name": "get_policies", "description": "Cancellation, deposit and rescheduling policies",
     "parameters": {"type": "object", "properties": {}}},
    {"name": "search_faq", "description": "Search verified FAQ knowledge base",
     "parameters": {"type": "object", "properties": {
         "question": {"type": "string"}}, "required": ["question"]}},
]

FUNCS = {"list_services": list_services, "get_price": get_price,
         "get_policies": get_policies, "search_faq": search_faq}


def register(reg):
    for name, schema in zip([s["name"] for s in SCHEMAS], SCHEMAS):
        reg.register(name, schema, FUNCS[name])
