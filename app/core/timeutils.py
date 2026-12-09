"""Timezone helpers — all timestamps are stored in UTC.

Clinic timezone defaults to Europe/London (client is UK-based);
change TZ in .env if a clinic sits elsewhere. Jalali helpers are kept
for Persian-speaking channels and can be removed if not needed.
"""
from datetime import datetime, timezone

import jdatetime

from app.config import get_settings


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def clinic_tz_offset_minutes() -> int:
    """Current offset of the clinic timezone from UTC, in minutes."""
    from zoneinfo import ZoneInfo
    dt = now_utc().astimezone(ZoneInfo(get_settings().TZ))
    return int(dt.utcoffset().total_seconds() // 60)


def utc_to_clinic(dt: datetime) -> datetime:
    """Convert UTC datetime to clinic-local naive datetime."""
    from zoneinfo import ZoneInfo
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(ZoneInfo(get_settings().TZ)).replace(tzinfo=None)


def clinic_now() -> datetime:
    return utc_to_clinic(now_utc())


def to_jalali(dt: datetime) -> jdatetime.datetime:
    return jdatetime.datetime.fromgregorian(datetime=utc_to_clinic(dt))


def jalali_str(dt: datetime, with_time: bool = False) -> str:
    j = to_jalali(dt)
    s = f"{j.year:04d}/{j.month:02d}/{j.day:02d}"
    if with_time:
        s += f" {j.hour:02d}:{j.minute:02d}"
    return s


def clinic_date_utc_range(day: datetime) -> tuple[datetime, datetime]:
    """Start and end of a clinic-local calendar day, returned as UTC."""
    start_local = day.replace(hour=0, minute=0, second=0, microsecond=0)
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(get_settings().TZ)
    start_utc = start_local.replace(tzinfo=tz).astimezone(timezone.utc)
    end_utc = start_utc + __import__("datetime").timedelta(hours=23, minutes=59, seconds=59)
    return start_utc, end_utc
