"""Standard message -> customer + conversation -> agent. One entry for all channels."""
import logging

from sqlalchemy.orm import Session

from app.agent.orchestrator import handle_message
from app.connectors.base import IncomingMessage
from app.core.constants import Channel
from app.core.idempotency import already_processed, mark_processed
from app.core.text_utils import normalize_phone
from app.models.conversation import Conversation, Message
from app.services import customer_service

log = logging.getLogger("connectors")


def process_incoming(db: Session, clinic_id: str, msg: IncomingMessage,
                     channel: str | None = None) -> dict:
    """Dedup -> find/create customer -> agent -> reply dict."""
    channel = channel or msg.channel
    event_key = f"{channel}:{msg.external_id}" if msg.external_id else None
    if event_key and already_processed(db, event_key):
        log.info("duplicate event ignored: %s", event_key)
        return {"reply": None, "duplicate": True}

    phone = normalize_phone(msg.thread_id)
    cust = None
    if phone:
        cust = customer_service.get_or_create(
            db, clinic_id, phone, msg.customer_name, channel=channel)
    # thread_id not being a phone (web widget, email...) is fine:
    # the conversation works anonymous and the booking flow collects the phone.

    result = handle_message(
        db, clinic_id, channel, msg.thread_id, msg.text or "",
        customer_phone=phone, customer_name=msg.customer_name)

    # link conversation to the customer record
    conv = db.query(Conversation).filter_by(
        clinic_id=clinic_id, channel=channel,
        channel_thread_id=msg.thread_id).first()
    if conv and not conv.customer_id and cust:
        conv.customer_id = cust.id
        db.commit()

    # receipt photo came with the message -> record as pending payment
    if msg.media_url and result.get("intent") == "payment":
        _record_receipt(db, clinic_id, msg, cust.id)

    if event_key:
        mark_processed(db, event_key, "webhook", result.get("reply", "")[:200])
    return result


def _record_receipt(db: Session, clinic_id: str, msg: IncomingMessage,
                    customer_id: str) -> None:
    from app.services import payment_service
    from app.models.appointment import Appointment
    # latest temp/confirmed appointment of this customer
    a = db.query(Appointment).filter_by(
        clinic_id=clinic_id, customer_id=customer_id).order_by(
        Appointment.created_at.desc()).first()
    if not a:
        return
    try:
        payment_service.record_payment(
            db, clinic_id, a.id, a.deposit_amount or a.price_amount,
            method="receipt_image", receipt_image_url=msg.media_url)
    except Exception as e:
        log.warning("receipt recording failed: %s", e)
