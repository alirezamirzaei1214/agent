"""Email connector — mock now; SMTP config arrives with production deployment."""
import os

from app.connectors.base import BaseConnector, OutgoingMessage


class EmailConnector(BaseConnector):
    name = "email"

    def is_configured(self) -> bool:
        return bool(os.getenv("SMTP_HOST", ""))

    def send(self, msg: OutgoingMessage) -> dict:
        import logging
        logging.getLogger("connectors").info(
            "MOCK EMAIL -> %s: %s", msg.thread_id, msg.text[:80])
        return {"ok": True}
