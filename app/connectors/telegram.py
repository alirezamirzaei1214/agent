"""Telegram connector (Bot API) — first live channel: send, receive, receipt photos."""
import os

import requests

from app.connectors.base import BaseConnector, IncomingMessage, OutgoingMessage


class TelegramConnector(BaseConnector):
    name = "telegram"

    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.api = f"https://api.telegram.org/bot{self.token}"

    def is_configured(self) -> bool:
        return bool(self.token)

    def send(self, msg: OutgoingMessage) -> dict:
        try:
            r = requests.post(f"{self.api}/sendMessage",
                              json={"chat_id": msg.thread_id, "text": msg.text},
                              timeout=15)
            if r.status_code == 200:
                return {"ok": True}
            return {"ok": False, "error": f"telegram {r.status_code}: {r.text[:120]}"}
        except Exception as e:
            return {"ok": False, "error": str(e)[:200]}

    def get_updates(self, offset: int | None = None) -> list[IncomingMessage]:
        """Long-poll (dev convenience; webhooks are preferred in production)."""
        if not self.is_configured():
            return []
        params = {"timeout": 25}
        if offset:
            params["offset"] = offset
        r = requests.get(f"{self.api}/getUpdates", params=params, timeout=30)
        updates = r.json().get("result", [])
        msgs = []
        for u in updates:
            m = u.get("message") or {}
            if not m:
                continue
            photo = (m.get("photo") or [None])[-1]
            media = None
            if photo:
                media = self._file_url(photo.get("file_id"))
            msgs.append(IncomingMessage(
                channel="telegram",
                thread_id=str(m["chat"]["id"]),
                text=m.get("text") or m.get("caption") or "",
                customer_name=(m.get("from") or {}).get("first_name"),
                media_url=media,
                external_id=str(m.get("message_id")),
            ))
        return msgs

    def _file_url(self, file_id: str) -> str | None:
        r = requests.get(f"{self.api}/getFile", params={"file_id": file_id}, timeout=15)
        path = (r.json().get("result") or {}).get("file_path")
        return f"https://api.telegram.org/file/bot{self.token}/{path}" if path else None
