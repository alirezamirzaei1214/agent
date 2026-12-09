"""Formats replies per channel. Keeps tone consistent; prices are formatted
from structured tool data only (never re-typed by the LLM)."""
from app.core.constants import Channel


def format_price(amount: int) -> str:
    """Amounts are stored in minor units (pence)."""
    pounds = amount / 100
    if pounds == int(pounds):
        return f"£{int(pounds):,}"
    return f"£{pounds:,.2f}"


def format_duration(minutes: int) -> str:
    h, m = divmod(minutes, 60)
    return f"{h}h {m}min" if h else f"{m} minutes"


def format_slot(slot: dict) -> str:
    from datetime import datetime
    dt = datetime.fromisoformat(slot["start_at"])
    return dt.strftime("%A %d %B at %H:%M")


def for_channel(text: str, channel: str) -> str:
    if channel == Channel.SMS:
        return text[:320]  # single SMS chunk
    if channel == Channel.TELEGRAM:
        return text[:4000]
    return text


def booking_summary(appt: dict, service_name: str, specialist_name: str) -> str:
    from datetime import datetime
    dt = datetime.fromisoformat(appt["start_at"])
    return (
        f"Your appointment is held (not final yet):\n"
        f"• Service: {service_name}\n"
        f"• With: {specialist_name}\n"
        f"• When: {dt.strftime('%A %d %B at %H:%M')}\n"
        f"• Deposit due: {format_price(appt['deposit_amount'])}\n"
        f"Reference: {appt.get('appointment_id', appt.get('id', ''))[:8]}. It is confirmed as soon as the deposit "
        f"is verified — I'll send the payment details now."
    )
