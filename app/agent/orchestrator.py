"""The brain: message -> intent -> context -> LLM/tools loop -> guarded reply.

Flow:
1. Load/create conversation, save the incoming message.
2. Classify intent. Emergency/complaint -> immediate human handoff.
3. If a booking is in progress (state.stage == 'booking'), continue that flow
   regardless of the detected intent of a single message.
4. With an LLM key: tool-call loop. Without: deterministic tool-driven flow.
5. Guardrails scrub the reply (no invented prices, no medical advice).
6. Save and return the reply.
"""
import logging

from sqlalchemy.orm import Session

from app.agent import intent_classifier, prompts
from app.agent.conversation_state import load_state, next_missing_field, save_state
from app.agent.guardrails import check_reply, extract_price_tokens, requires_human
from app.agent.llm_client import get_llm
from app.agent.rag.retriever import retrieve
from app.agent.response_formatter import booking_summary, format_price, for_channel
from app.agent.tools.registry import build_all_tools
from app.core.constants import Channel, Intent
from app.models.conversation import Conversation, Message
from app.services import clinic_service, knowledge_service

log = logging.getLogger("agent")

MAX_TOOL_ROUNDS = 4


def _get_or_create_conversation(db: Session, clinic_id: str, channel: str,
                                thread_id: str) -> Conversation:
    conv = db.query(Conversation).filter_by(
        clinic_id=clinic_id, channel=channel, channel_thread_id=thread_id).first()
    if not conv:
        conv = Conversation(clinic_id=clinic_id, channel=channel,
                            channel_thread_id=thread_id)
        db.add(conv)
        db.commit()
        db.refresh(conv)
    return conv


def _save_message(db: Session, conv: Conversation, direction: str, sender: str,
                  body: str) -> None:
    db.add(Message(clinic_id=conv.clinic_id, conversation_id=conv.id,
                   direction=direction, sender=sender, body=body))
    db.commit()


def handle_message(db: Session, clinic_id: str, channel: str, thread_id: str,
                   text: str, customer_phone: str | None = None,
                   customer_name: str | None = None) -> dict:
    """Main entry point used by channels (telegram, web widget...) and the CLI."""
    conv = _get_or_create_conversation(db, clinic_id, channel, thread_id)
    _save_message(db, conv, "in", "customer", text)

    intent = intent_classifier.classify(text)
    conv.intent = intent
    db.commit()

    # 1) safety first: emergencies and complaints always go to humans
    if requires_human(intent):
        tools = build_all_tools(db, clinic_id)
        result = tools.execute("escalate_to_human", {
            "conversation_id": conv.id, "reason": intent, "summary": text[:200]})
        reply = (prompts.REFUSAL_MEDICAL if intent == Intent.EMERGENCY
                 else "I'm really sorry to hear that. A member of our team will "
                      "contact you personally very soon to make this right.")
        _save_message(db, conv, "out", "agent", reply)
        return {"reply": reply, "intent": intent, "conversation_id": conv.id,
                "handoff": result.get("data")}

    state = load_state(conv)
    tools = build_all_tools(db, clinic_id)
    llm = get_llm()
    allowed_prices: set[str] = set()

    if llm.__class__.__name__ != "RuleBasedLLM":
        reply, allowed_prices = _llm_reply(db, clinic_id, conv, text, intent, state, tools, llm)
    else:
        reply, allowed_prices = _rule_based_reply(
            db, clinic_id, conv, intent, text, state, tools)

    reply = for_channel(reply, channel)
    reply, violations = check_reply(reply, allowed_prices)
    if violations:
        log.info("guardrails: %s", violations)
    save_state(db, conv, state)
    _save_message(db, conv, "out", "agent", reply)
    return {"reply": reply, "intent": intent, "conversation_id": conv.id,
            "handoff": None}


# ---------------------------------------------------------------- LLM path

def _llm_reply(db, clinic_id, conv, text, intent, state, tools, llm):
    history = [{"role": "user", "content": text}]
    system = prompts.SYSTEM_PROMPT.format(
        clinic_name=_clinic_name(db, clinic_id), tool_names=", ".join(tools.names()))
    if state.get("stage") == "booking":
        system += "\n" + prompts.BOOKING_PROMPT.format(
            state=state, missing=next_missing_field(state))
    collected: set[str] = set()
    final_text = ""
    for _ in range(MAX_TOOL_ROUNDS):
        try:
            resp = llm.chat(system, history, tools.schemas())
        except Exception as e:
            # LLM provider down/unauthorised: never crash the channel,
            # fall back to the deterministic flow so the demo keeps working
            logging.getLogger("agent").warning("LLM call failed (%s) — falling back to rule-based", e)
            return _rule_based_reply(db, clinic_id, conv, intent, text, state, tools)
        if resp.text:
            final_text = resp.text
        if not resp.tool_calls:
            break
        for call in resp.tool_calls:
            result = tools.execute(call["name"], call["arguments"])
            data = result.get("data") or {}
            for v in (data.values() if isinstance(data, dict) else []):
                if isinstance(v, int) and v > 1000:
                    collected.add(format_price(v))
            history.append({"role": "tool", "name": call["name"],
                            "content": str(result)[:2000]})
    return (final_text or "Could you tell me a bit more so I can help?"), collected


# ------------------------------------------------------- rule-based path

def _match_service(db, clinic_id, text: str):
    """Fuzzy service match: any significant word of the service name in the text."""
    rows = clinic_service.list_services(db, clinic_id)
    words = [w for w in (text or "").lower().replace("'", "").split() if len(w) > 3]
    for s in rows:
        name_words = [w for w in s.name.lower().split() if len(w) > 3]
        if any(w in words for w in name_words):
            return s
    return None


def _rule_based_reply(db, clinic_id, conv, intent, text, state, tools):
    """Deterministic flow: answers strictly from tools/FAQ, no LLM needed."""

    # a booking in progress always continues first
    if state.get("stage") == "booking" or intent == Intent.BOOK:
        state["stage"] = "booking"
        return _booking_flow(db, clinic_id, text, state, tools)

    if intent == Intent.CANCEL:
        return ("I can help with that. Could you send me your booking reference "
                "(it looks like 'a1b2c3d4')? Our cancellation policy: free up to "
                "24 hours before your appointment."), set()

    if intent == Intent.PAYMENT:
        return ("You can pay the deposit by card over the phone or by bank transfer — "
                "our team will send the details. If you've already paid, send the "
                "receipt here and I'll pass it to our team to verify."), set()

    # info intents: answer strictly from FAQ / tools
    faq_result = tools.execute("search_faq", {"question": text})
    for hit in (faq_result.get("data") or []) if faq_result.get("ok") else []:
        if isinstance(hit, dict) and hit.get("answer"):
            # FAQ answers are verified knowledge — their prices are sanctioned
            return hit["answer"], set(extract_price_tokens(hit["answer"]))

    price = tools.execute("get_price", {"service_name": text})
    if price.get("ok") and price["data"].get("found"):
        d = price["data"]
        p = format_price(d["price"])
        return (f"{d['service']} is {p} per session, taking about "
                f"{d['duration_minutes']} minutes."), {p}

    listing = tools.execute("list_services", {})
    names = ", ".join(s["name"] for s in listing.get("data", []))
    return (f"I want to make sure you get the right answer. We offer: {names}. "
            "You can ask me about prices, opening hours or booking — or I can "
            "have a team member call you."), set()


def _booking_flow(db, clinic_id, text, state, tools):
    """Step-by-step booking data collection, entirely tool-driven."""
    missing = next_missing_field(state)

    if missing == "service":
        svc = _match_service(db, clinic_id, text)
        if svc:
            state["service"] = svc.name
            state["specialist"] = "any"
            slots_result = tools.execute("get_free_slots", {"service_name": svc.name})
            sd = slots_result.get("data") or {}
            if sd.get("count"):
                state["_service_id"] = sd["service_id"]
                options = sd["slots"][:5]
                state["_slot_map"] = {str(i + 1): s for i, s in enumerate(options)}
                opts = "\n".join(
                    f"{i+1}. {s['start_at'][:16].replace('T', ' ')}"
                    for i, s in enumerate(options))
                return (f"Great choice — {svc.name}. Here are the next available "
                        f"times:\n{opts}\nWhich number suits you?"), set()
            return (f"Great choice — {svc.name}. I couldn't find free slots right "
                    "now. Shall I check further ahead or add you to the waitlist?"), set()
        listing = tools.execute("list_services", {})
        names = ", ".join(s["name"] for s in listing.get("data", []))
        return ("Lovely — I can book that for you. We offer: " + names +
                ". Which service would you like?"), set()

    if missing in ("date", "time"):
        if text.strip() in state.get("_slot_map", {}):
            slot = state["_slot_map"][text.strip()]
            state["_slot"] = slot
            state["date"] = "chosen"
            state["time"] = "chosen"
            return "Perfect. What's the best phone number to confirm your booking?", set()
        if state.get("_slot_map"):
            return "Please pick one of the numbered options above (1-5).", set()
        # lost the slot map (e.g. restart) — re-fetch
        state.pop("service", None)
        state.pop("specialist", None)
        return _booking_flow(db, clinic_id, text, state, tools)

    if missing == "phone":
        digits = "".join(ch for ch in text if ch.isdigit())
        if len(digits) < 7:
            return ("That number looks a bit short — could you send your full "
                    "phone number?"), set()
        state["phone"] = digits
        return "Thank you! And your full name, please?", set()

    if missing == "name":
        state["name"] = text.strip()[:80]
        slot = state.get("_slot")
        if not slot or not state.get("_service_id") or not state.get("phone"):
            for k in ("service", "specialist", "date", "time", "phone", "name",
                      "_slot", "_slot_map", "_service_id"):
                state.pop(k, None)
            state["stage"] = "booking"
            return ("I lost track of our booking steps — sorry! "
                    "Which service would you like to book?"), set()
        result = tools.execute("create_temp_booking", {
            "customer_phone": state["phone"], "customer_name": state["name"],
            "service_id": state["_service_id"],
            "specialist_id": slot["specialist_id"],
            "start_at": slot["start_at"]})
        if result.get("ok"):
            d = result["data"]
            deposit_p = format_price(d["deposit_amount"])
            summary = booking_summary(d, state.get("service", "your service"),
                                      "our specialist")
            for k in ("service", "specialist", "date", "time", "phone", "name",
                      "_slot", "_slot_map", "_service_id", "stage"):
                state.pop(k, None)
            state["booked"] = d["appointment_id"]
            return summary, {deposit_p}
        return ("That slot was just taken — sorry! Shall I fetch the next "
                "available times?"), set()

    return "Your booking is being held. You'll get payment details shortly.", set()


def _clinic_name(db: Session, clinic_id: str) -> str:
    try:
        return clinic_service.get_clinic(db, clinic_id).name
    except Exception:
        return "the clinic"
