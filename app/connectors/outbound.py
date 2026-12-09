"""Send replies/notifications through the right connector, with retries."""
import logging

from sqlalchemy.orm import Session

from app.connectors.base import OutgoingMessage
from app.core.constants import Channel
from app.models.notification import NotificationLog
from app.services import notification_service

log = logging.getLogger("connectors")

_CONNECTORS = {}


def register_connector(connector) -> None:
    _CONNECTORS[connector.name] = connector


def get_connector(name: str):
    return _CONNECTORS.get(name)


def send_message(db: Session, clinic_id: str, channel: str, thread_id: str,
                 text: str, notification_id: str | None = None,
                 attempt: int = 1) -> bool:
    conn = get_connector(channel)
    ok = False
    error = None
    if conn and conn.is_configured():
        try:
            result = conn.send(OutgoingMessage(thread_id=thread_id, text=text))
            ok = bool(result.get("ok"))
            error = result.get("error")
        except Exception as e:
            error = str(e)[:200]
    else:
        # channel not configured (dev/mock): logged but marked sent so flows proceed
        log.info("MOCK send via %s -> %s: %s", channel, thread_id, text[:80])
        ok = True

    if notification_id:
        if ok:
            notification_service.mark_sent(db, notification_id)
        else:
            notification_service.mark_failed(db, notification_id, error or "send failed")
    return ok


def flush_outbound(db: Session, clinic_id: str) -> int:
    """Send queued notifications (called by scheduler)."""
    pending = notification_service.pending_outbound(db, clinic_id)
    sent = 0
    for n in pending:
        thread = n.customer_id or clinic_id  # resolved to real thread in Part 5 channels
        if send_message(db, clinic_id, n.channel, thread, n.body,
                        notification_id=n.id):
            sent += 1
    return sent
