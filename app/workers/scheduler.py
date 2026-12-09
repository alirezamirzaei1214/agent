"""Simple in-process scheduler — replaced by a real worker in docker/prod."""
import asyncio

from app.core.logging import setup_logging
from app.db.session import SessionLocal
from app.workers import tasks

setup_logging()
import logging
log = logging.getLogger("scheduler")


async def run_loop(interval_seconds: int = 300) -> None:
    """Every 5 minutes: expire temp bookings, queue reminders, retry failures."""
    while True:
        try:
            db = SessionLocal()
            try:
                expired = tasks.job_expire_temp_bookings(db)
                if expired:
                    log.info("expired temp bookings: %s", expired)
            finally:
                db.close()
        except Exception as e:  # keep the loop alive
            log.error("scheduler error: %s", e)
        await asyncio.sleep(interval_seconds)
