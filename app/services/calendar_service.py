"""Computes genuinely free slots — the single source of truth for availability."""
from datetime import datetime, time, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.constants import AppointmentStatus
from app.core.errors import NotFound, ValidationFailed
from app.models.appointment import Appointment
from app.models.service import Service
from app.models.staff import TimeOff, WorkSchedule
from app.services import clinic_service

WEEKDAY_INDEX = {"monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
                 "friday": 4, "saturday": 5, "sunday": 6}


def _busy_ranges(db: Session, clinic_id: str, specialist_id: str,
                 day_start: datetime, day_end: datetime) -> list[tuple[datetime, datetime]]:
    """Confirmed + temp bookings and time-off, as UTC ranges."""
    rows = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.specialist_id == specialist_id,
        Appointment.status.in_(clinic_service.active_appointment_states()),
        Appointment.start_at < day_end,
        Appointment.end_at > day_start,
    ).all()
    ranges = [(r.start_at, r.end_at) for r in rows]
    offs = db.query(TimeOff).filter(
        TimeOff.clinic_id == clinic_id,
        TimeOff.start_at < day_end,
        TimeOff.end_at > day_start,
        (TimeOff.specialist_id == specialist_id) | (TimeOff.specialist_id.is_(None)),
    ).all()
    ranges += [(o.start_at, o.end_at) for o in offs]
    return ranges


def _merge(ranges: list[tuple[datetime, datetime]]) -> list[tuple[datetime, datetime]]:
    if not ranges:
        return []
    ranges.sort()
    out = [ranges[0]]
    for s, e in ranges[1:]:
        if s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def free_slots(db: Session, clinic_id: str, service_id: str,
               date_from: datetime, date_to: datetime,
               specialist_id: str | None = None) -> list[dict]:
    """Free slots between date_from and date_to (UTC), honouring schedules,
    breaks, time off, buffer and existing bookings."""
    svc = db.get(Service, service_id)
    if not svc or svc.clinic_id != clinic_id:
        raise NotFound("Service")
    # normalise everything to naive UTC (sqlite stores naive datetimes)
    if date_from.tzinfo is not None:
        date_from = date_from.astimezone(timezone.utc).replace(tzinfo=None)
    if date_to.tzinfo is not None:
        date_to = date_to.astimezone(timezone.utc).replace(tzinfo=None)
    if date_to <= date_from:
        raise ValidationFailed("date_to must be after date_from")

    need = timedelta(minutes=svc.duration_minutes)
    gap = timedelta(minutes=svc.buffer_minutes)
    block = need + gap

    schedules = clinic_service.list_schedules(db, clinic_id, specialist_id)
    eligible = specialist_id or clinic_service.service_specialist_ids(
        db, clinic_id, service_id) or None
    schedules = [s for s in schedules if not eligible or s.specialist_id in eligible]
    if not schedules:
        return []

    now = datetime.now(timezone.utc).replace(tzinfo=None)  # naive UTC to match stored datetimes
    slots, seen = [], set()
    day = date_from.replace(hour=0, minute=0, second=0, microsecond=0)
    while day <= date_to:
        weekday = day.weekday()  # Monday=0 (UK locale)
        for sch in [s for s in schedules if s.weekday == weekday]:
            day_start = day.replace(hour=sch.start_time.hour, minute=sch.start_time.minute)
            day_end = day.replace(hour=sch.end_time.hour, minute=sch.end_time.minute)
            busy = _merge(_busy_ranges(db, clinic_id, sch.specialist_id, day_start, day_end))
            t = day_start
            while t + need <= day_end:
                slot_start, slot_end = t, t + need
                after = slot_end + gap
                # inside the lunch break?
                if sch.break_start and sch.break_end:
                    b_start = day.replace(hour=sch.break_start.hour, minute=sch.break_start.minute)
                    b_end = day.replace(hour=sch.break_end.hour, minute=sch.break_end.minute)
                    if slot_start < b_end and b_start < after:
                        t = b_end
                        continue
                # overlaps an existing booking or time off?
                if any(slot_start < be and bs < after for bs, be in busy):
                    t = slot_start + timedelta(minutes=sch.slot_minutes)
                    continue
                # must start in the future and align to slot grid
                if slot_start > now and slot_start.strftime("%H:%M") not in seen:
                    slots.append({"start_at": slot_start.isoformat(),
                                  "end_at": slot_end.isoformat(),
                                  "specialist_id": sch.specialist_id})
                    seen.add(slot_start.strftime("%H:%M"))
                t += timedelta(minutes=sch.slot_minutes)
        day += timedelta(days=1)
    slots.sort(key=lambda s: s["start_at"])
    return slots


def is_slot_free(db: Session, clinic_id: str, service_id: str, specialist_id: str,
                 start_at: datetime) -> bool:
    """Re-check right before booking — race-condition safety net."""
    svc = db.get(Service, service_id)
    if not svc:
        raise NotFound("Service")
    if start_at.tzinfo is not None:
        start_at = start_at.astimezone(timezone.utc).replace(tzinfo=None)
    slot_end = start_at + timedelta(minutes=svc.duration_minutes)
    after = slot_end + timedelta(minutes=svc.buffer_minutes)
    clash = db.query(Appointment).filter(
        Appointment.clinic_id == clinic_id,
        Appointment.specialist_id == specialist_id,
        Appointment.status.in_(clinic_service.active_appointment_states()),
        Appointment.start_at < after,
        Appointment.end_at > start_at,
    ).first()
    if clash:
        return False
    off = db.query(TimeOff).filter(
        TimeOff.clinic_id == clinic_id,
        TimeOff.start_at < after,
        TimeOff.end_at > start_at,
        (TimeOff.specialist_id == specialist_id) | (TimeOff.specialist_id.is_(None)),
    ).first()
    return off is None
