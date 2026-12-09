"""Demo/test seed data — called by scripts/seed_demo.py."""
from datetime import datetime, time, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.appointment import Appointment
from app.models.clinic import Branch, Clinic, ClinicPolicy, Room
from app.models.customer import Customer
from app.models.knowledge import KnowledgeEntry
from app.models.service import Service, ServicePrice
from app.models.staff import Specialist, SpecialistService, WorkSchedule
from app.models.user import User


def seed(db: Session) -> dict:
    clinic = Clinic(name="Glow Aesthetics Clinic", phone="+442071234567",
                    address="12 Harley Street, London")
    db.add(clinic)
    db.flush()

    branch = Branch(clinic_id=clinic.id, name="Central London Branch",
                    address="12 Harley Street, London")
    db.add(branch)
    db.flush()
    db.add(ClinicPolicy(
        clinic_id=clinic.id, deposit_required=True, deposit_default_amount=5000,
        cancel_free_until_hours=24, cancel_penalty_percent=30, reschedule_until_hours=12,
        rules_text="Free cancellation up to 24 hours before the appointment. "
                   "After that, 30% of the deposit is retained.",
    ))
    room = Room(clinic_id=clinic.id, branch_id=branch.id, name="Laser Room 1", kind="device")
    db.add(room)

    admin = User(clinic_id=clinic.id, full_name="Demo Admin", username="admin",
                 password_hash=hash_password("admin1234"), role="owner")
    reception = User(clinic_id=clinic.id, full_name="Demo Receptionist", username="reception",
                     password_hash=hash_password("reception123"), role="reception")
    db.add_all([admin, reception])

    svc_laser = Service(clinic_id=clinic.id, name="Full Body Laser Hair Removal",
                        category="Laser", duration_minutes=45, buffer_minutes=10,
                        deposit_amount=5000, requires_room=True)
    svc_facial = Service(clinic_id=clinic.id, name="Deep Cleansing Facial",
                         category="Skin", duration_minutes=60, deposit_amount=2500)
    db.add_all([svc_laser, svc_facial])
    db.flush()
    today = datetime.now(timezone.utc)
    for svc, price in [(svc_laser, 60000), (svc_facial, 32000)]:
        db.add(ServicePrice(clinic_id=clinic.id, service_id=svc.id, amount=price,
                            effective_from=today, is_current=True, note="demo price"))

    dr = Specialist(clinic_id=clinic.id, full_name="Dr. Sarah Mitchell", title="Dermatologist",
                    bio="10 years of experience")
    tech = Specialist(clinic_id=clinic.id, full_name="Emma Carter", title="Laser Technician")
    db.add_all([dr, tech])
    db.flush()
    db.add_all([
        SpecialistService(clinic_id=clinic.id, specialist_id=dr.id, service_id=svc_facial.id),
        SpecialistService(clinic_id=clinic.id, specialist_id=tech.id, service_id=svc_laser.id),
        SpecialistService(clinic_id=clinic.id, specialist_id=tech.id, service_id=svc_facial.id),
    ])
    # Mon-Fri weekly schedules (weekday 0=Monday in UK locale)
    for i in range(5):
        for spec, start, end in [(tech, "10:00", "19:00"), (dr, "12:00", "18:00")]:
            db.add(WorkSchedule(clinic_id=clinic.id, specialist_id=spec.id, weekday=i,
                                start_time=time.fromisoformat(start),
                                end_time=time.fromisoformat(end), slot_minutes=30,
                                break_start=time(15, 0), break_end=time(16, 0)))

    c1 = Customer(clinic_id=clinic.id, full_name="Alice Brown", phone="+447700900123",
                  communication_consent=True)
    c2 = Customer(clinic_id=clinic.id, full_name="Jane Wilson", phone="+447700900456",
                  telegram_id="123456789", communication_consent=True)
    db.add_all([c1, c2])
    db.flush()
    db.add(Appointment(clinic_id=clinic.id, branch_id=branch.id, customer_id=c1.id,
                       specialist_id=tech.id, service_id=svc_laser.id, room_id=room.id,
                       status="confirmed", start_at=today + timedelta(days=1, hours=3),
                       end_at=today + timedelta(days=1, hours=3, minutes=45),
                       duration_minutes=45, price_amount=60000, deposit_amount=5000,
                       source_channel="panel", created_by="agent"))

    db.add_all([
        KnowledgeEntry(clinic_id=clinic.id, question="How much does full body laser cost?",
                       answer="Full body laser hair removal is GBP 600 per session; "
                              "each session takes about 45 minutes.",
                       category="Pricing", keywords="laser,price,cost"),
        KnowledgeEntry(clinic_id=clinic.id, question="What are your opening hours?",
                       answer="Monday to Friday 10:00-19:00. We are closed on weekends.",
                       category="Hours", keywords="hours,opening,closed"),
        KnowledgeEntry(clinic_id=clinic.id, question="What is your cancellation policy?",
                       answer="Cancellation is free up to 24 hours before the appointment; "
                              "after that 30% of the deposit is retained.",
                       category="Policies", keywords="cancel,cancellation,deposit"),
    ])
    db.commit()
    return {"clinic_id": clinic.id, "admin": "admin", "password": "admin1234"}
