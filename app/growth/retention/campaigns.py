"""Feature 3: return campaigns — ONLY for customers with communication consent."""
from sqlalchemy.orm import Session

from app.growth.models import Campaign
from app.growth.retention.segments import segment
from app.services import notification_service


def create_campaign(db: Session, clinic_id: str, name: str, segment_name: str,
                    message_text: str, channel: str = "sms") -> dict:
    """Campaign draft. Recipients are resolved at send time with consent filter."""
    c = Campaign(clinic_id=clinic_id, name=name, segment=segment_name,
                 channel=channel, message_text=message_text, status="draft")
    db.add(c)
    db.commit()
    db.refresh(c)
    return {"id": c.id, "status": c.status}


def send_campaign(db: Session, clinic_id: str, campaign_id: str) -> dict:
    c = db.get(Campaign, campaign_id)
    if not c or c.clinic_id != clinic_id:
        return {"error": "campaign not found"}
    if c.status == "sent":
        return {"error": "already sent"}  # no duplicate sends
    seg = segment(db, clinic_id)
    recipients = seg.get(c.segment, [])
    sent = 0
    for r in recipients:
        cust = db.get(__import__("app.models.customer", fromlist=["Customer"]).Customer, r["customer_id"])
        if not cust or not cust.communication_consent:
            continue  # HARD RULE: no consent, no message
        notification_service._log(db, clinic_id, cust.id, None, c.channel,
                                  f"campaign:{c.id}", c.message_text or "",
                                  dedup_key=f"campaign:{c.id}:{cust.id}")
        sent += 1
    c.status = "sent"
    c.sent_count = sent
    db.commit()
    return {"id": c.id, "sent": sent, "skipped_no_consent": len(recipients) - sent}
