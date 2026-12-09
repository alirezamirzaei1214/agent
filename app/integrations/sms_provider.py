"""SMS adapter — mock for now; real provider wired in Part 4."""
from app.core.logging import setup_logging
setup_logging()
import logging
log = logging.getLogger("sms")


def send(to: str, body: str) -> dict:
    log.info("MOCK SMS -> %s: %s", to, body[:80])
    return {"ok": True, "provider": "mock"}
