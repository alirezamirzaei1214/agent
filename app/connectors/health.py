"""Health of each channel connection."""
import os

from app.connectors.outbound import _CONNECTORS


def channel_status() -> dict:
    configured = {c.name: c.is_configured() for c in _CONNECTORS.values()}
    all_channels = ["telegram", "web_widget", "sms", "email", "whatsapp", "instagram"]
    return {ch: {"configured": configured.get(ch, False),
                 "mode": "live" if configured.get(ch) else "mock"}
            for ch in all_channels}
