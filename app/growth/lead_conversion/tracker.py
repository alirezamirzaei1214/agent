"""Feature 1: auto-track enquiries (leads) from every channel."""
from sqlalchemy.orm import Session

from app.growth.models import AutomationEvent
from app.models.customer import Customer, Lead


def track_enquiry(db: Session, clinic_id: str, customer: Customer,
                  source_channel: str, interest: str | None = None) -> Lead | None:
    """A customer without any booking is a lead — created automatically."""
    existing = db.query(Lead).filter_by(clinic_id=clinic_id, customer_id=customer.id).first()
    if existing:
        if interest:
            existing.interest = interest
        db.commit()
        return existing
    lead = Lead(clinic_id=clinic_id, customer_id=customer.id,
                source_channel=source_channel, interest=interest, status="new")
    db.add(lead)
    db.add(AutomationEvent(clinic_id=clinic_id, kind="lead_tracked", automated="true",
                           channel=source_channel, ref_id=customer.id))
    db.commit()
    db.refresh(lead)
    return lead


def mark_contacted(db: Session, clinic_id: str, lead_id: str) -> Lead | None:
    lead = db.get(Lead, lead_id)
    if lead and lead.clinic_id == clinic_id:
        lead.status = "contacted"
        lead.last_contact_at = str(datetime.now(timezone.utc))
        db.commit()
    return lead


from datetime import datetime, timezone  # noqa: E402
