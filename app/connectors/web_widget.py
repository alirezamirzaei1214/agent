"""Website chat widget connector — no external API needed, works immediately."""
from app.connectors.base import BaseConnector, OutgoingMessage


class WebWidgetConnector(BaseConnector):
    name = "web_widget"

    def is_configured(self) -> bool:
        return True  # always available: served by this same backend

    def send(self, msg: OutgoingMessage) -> dict:
        # Replies are returned synchronously through the widget API endpoint,
        # so nothing to push here. Kept for interface completeness.
        return {"ok": True}
