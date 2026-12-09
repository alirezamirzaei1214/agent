"""Webhook entry for all channels: signature check + duplicate rejection."""
import hashlib
import hmac
import os

from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.orm import Session

from app.connectors import router as connectors_router
from app.connectors.base import IncomingMessage
from app.core.errors import PermissionDenied
from app.db.session import get_db
from app.models.clinic import Clinic

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


def _verify_signature(payload: bytes, signature: str | None) -> bool:
    """HMAC check when WEBHOOK_SECRET is set; open in dev otherwise."""
    secret = os.getenv("WEBHOOK_SECRET", "")
    if not secret:
        return True
    if not signature:
        return False
    expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


@router.post("/telegram/{clinic_id}")
async def telegram(clinic_id: str, request: Request,
                   x_telegram_bot_api_secret_token: str | None = Header(None),
                   db: Session = Depends(get_db)):
    payload = await request.body()
    expected = os.getenv("TELEGRAM_WEBHOOK_SECRET", "")
    if expected and x_telegram_bot_api_secret_token != expected:
        raise PermissionDenied("Bad webhook secret")
    update = await request.json()
    m = update.get("message") or {}
    if not m:
        return {"ok": True}  # edited messages, joins, etc.
    msg = IncomingMessage(
        channel="telegram", thread_id=str(m["chat"]["id"]),
        text=m.get("text") or m.get("caption") or "",
        customer_name=(m.get("from") or {}).get("first_name"),
        external_id=str(m.get("message_id")))
    result = connectors_router.process_incoming(db, clinic_id, msg)
    if result.get("reply"):
        from app.connectors.outbound import get_connector
        conn = get_connector("telegram")
        if conn and conn.is_configured():
            conn.send(type("O", (), {"thread_id": msg.thread_id,
                                     "text": result["reply"]})())
    return {"ok": True}


@router.post("/widget/{clinic_id}")
async def widget(clinic_id: str, request: Request, db: Session = Depends(get_db)):
    """Website chat widget: synchronous ask/reply, no external provider."""
    body = await request.json()
    msg = IncomingMessage(
        channel="web_widget",
        thread_id=body.get("thread_id") or "",
        text=body.get("text") or "",
        customer_name=body.get("name"),
        external_id=body.get("message_id"))
    if not msg.thread_id:
        import uuid
        msg.thread_id = f"web-{uuid.uuid4().hex[:10]}"
    result = connectors_router.process_incoming(db, clinic_id, msg)
    return {"ok": True, "thread_id": msg.thread_id, "reply": result.get("reply", "")}
