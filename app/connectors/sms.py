"""SMS connector — mock now; wire a UK provider (Twilio, MessageBird) here."""
import os

from app.connectors.base import BaseConnector, OutgoingMessage
from app.integrations import sms_provider


class SmsConnector(BaseConnector):
    name = "sms"

    def is_configured(self) -> bool:
        return bool(os.getenv("SMS_API_KEY", ""))

    def send(self, msg: OutgoingMessage) -> dict:
        if not self.is_configured():
            return sms_provider.send(msg.thread_id, msg.text)  # mock
        # real provider call goes here in Part 5 of the roadmap
        return sms_provider.send(msg.thread_id, msg.text)
