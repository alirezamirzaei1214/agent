"""Handoff tool: escalate to a human. Used for emergencies, complaints,
anything the knowledge base cannot answer."""
from app.services import handoff_service


def escalate_to_human(db, clinic_id, conversation_id: str, reason: str,
                      summary: str | None = None):
    t = handoff_service.open_ticket(db, clinic_id, conversation_id, reason, summary)
    return {"ticket_id": t.id, "status": t.status,
            "message": "A team member will contact you shortly"}


SCHEMAS = [
    {"name": "escalate_to_human", "description": "Escalate this conversation to a human staff member",
     "parameters": {"type": "object", "properties": {
         "conversation_id": {"type": "string"}, "reason": {"type": "string"},
         "summary": {"type": "string", "description": "brief context for the staff"}},
         "required": ["conversation_id", "reason"]}},
]

FUNCS = {"escalate_to_human": escalate_to_human}


def register(reg):
    for name, schema in zip([s["name"] for s in SCHEMAS], SCHEMAS):
        reg.register(name, schema, FUNCS[name])
