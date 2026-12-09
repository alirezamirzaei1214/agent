"""Common interface for every channel. The core never knows the channel type."""
from dataclasses import dataclass, field


@dataclass
class IncomingMessage:
    channel: str            # telegram / web_widget / sms / email / whatsapp / instagram
    thread_id: str          # channel-specific conversation key (chat_id, phone...)
    text: str
    customer_name: str | None = None
    media_url: str | None = None        # e.g. receipt photo
    external_id: str | None = None      # provider message id (idempotency)
    meta: dict = field(default_factory=dict)


@dataclass
class OutgoingMessage:
    thread_id: str
    text: str
    channel: str | None = None
    media_url: str | None = None


class BaseConnector:
    """Each channel implements send(); receive() is the webhook's job."""
    name = "base"

    def send(self, msg: OutgoingMessage) -> dict:
        raise NotImplementedError

    def is_configured(self) -> bool:
        return False
