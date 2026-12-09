"""Conversations, messages and human-handoff tickets."""
from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class Conversation(BaseModel, ClinicMixin):
    __tablename__ = "conversations"

    customer_id: Mapped[str | None] = mapped_column(ForeignKey("customers.id"), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    channel: Mapped[str] = mapped_column(String(30))         # telegram/web_widget/...
    channel_thread_id: Mapped[str | None] = mapped_column(String(120), index=True)  # e.g. telegram chat_id
    status: Mapped[str] = mapped_column(String(20), default="active", index=True)
    intent: Mapped[str | None] = mapped_column(String(30))   # latest detected intent
    state_data: Mapped[str | None] = mapped_column(Text)     # step-by-step booking state (JSON)


class Message(BaseModel, ClinicMixin):
    __tablename__ = "messages"

    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    direction: Mapped[str] = mapped_column(String(10))  # in | out
    sender: Mapped[str] = mapped_column(String(20))     # customer | agent | human | system
    body: Mapped[str] = mapped_column(Text)
    content_type: Mapped[str] = mapped_column(String(20), default="text")  # text/image
    media_url: Mapped[str | None] = mapped_column(String(500))
    intent: Mapped[str | None] = mapped_column(String(30))
    external_id: Mapped[str | None] = mapped_column(String(120), index=True)  # channel-level idempotency


class HandoffTicket(BaseModel, ClinicMixin):
    """Handoff ticket — the agent cannot answer or the topic is sensitive."""
    __tablename__ = "handoff_tickets"

    conversation_id: Mapped[str] = mapped_column(ForeignKey("conversations.id"), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    customer_id: Mapped[str | None] = mapped_column(ForeignKey("customers.id"))
    reason: Mapped[str] = mapped_column(String(30))   # emergency/complaint/unknown_price/...
    summary: Mapped[str | None] = mapped_column(Text)  # conversation summary for the human
    status: Mapped[str] = mapped_column(String(20), default="open", index=True)
    assigned_to: Mapped[str | None] = mapped_column(String(64))
    resolved_note: Mapped[str | None] = mapped_column(Text)
