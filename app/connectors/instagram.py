"""Instagram connector — needs the official Meta API and app review.
Interface is ready; activation is a business decision (see docs/channels.md)."""
import os

from app.connectors.base import BaseConnector, OutgoingMessage


class InstagramConnector(BaseConnector):
    name = "instagram"

    def is_configured(self) -> bool:
        return bool(os.getenv("INSTAGRAM_TOKEN", ""))

    def send(self, msg: OutgoingMessage) -> dict:
        if not self.is_configured():
            return {"ok": False, "error": "Instagram not configured (needs Meta app review)"}
        return {"ok": False, "error": "Instagram provider call not wired yet"}
