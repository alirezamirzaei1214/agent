"""WhatsApp connector — needs the official Meta Business API and platform approval.
Interface is ready; activation is a business decision (see docs/channels.md)."""
import os

from app.connectors.base import BaseConnector, OutgoingMessage


class WhatsAppConnector(BaseConnector):
    name = "whatsapp"

    def is_configured(self) -> bool:
        return bool(os.getenv("WHATSAPP_TOKEN", ""))  # stays False until approved

    def send(self, msg: OutgoingMessage) -> dict:
        if not self.is_configured():
            return {"ok": False, "error": "WhatsApp not configured (needs Meta Business API)"}
        # real Cloud API call: POST graph.facebook.com/v19/<phone_id>/messages
        return {"ok": False, "error": "WhatsApp provider call not wired yet"}
