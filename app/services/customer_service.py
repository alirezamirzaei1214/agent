"""CRM: register, search, duplicate handling, communication consent."""
from sqlalchemy.orm import Session

from app.core.errors import NotFound, ValidationFailed
from app.core.text_utils import normalize_phone
from app.models.customer import ConsentLog, Customer, Lead


def find_by_phone(db: Session, clinic_id: str, phone_raw: str) -> Customer | None:
    phone = normalize_phone(phone_raw)
    if not phone:
        return None
    return db.query(Customer).filter_by(clinic_id=clinic_id, phone=phone).first()


def get_customer(db: Session, clinic_id: str, customer_id: str) -> Customer:
    c = db.get(Customer, customer_id)
    if not c or c.clinic_id != clinic_id:
        raise NotFound("Customer")
    return c


def get_or_create(db: Session, clinic_id: str, phone_raw: str,
                  full_name: str | None = None, channel: str | None = None,
                  telegram_id: str | None = None) -> Customer:
    """One customer per phone per clinic — duplicates are never created."""
    phone = normalize_phone(phone_raw)
    if not phone:
        raise ValidationFailed("Invalid phone number")
    c = db.query(Customer).filter_by(clinic_id=clinic_id, phone=phone).first()
    if c:
        if full_name and not c.full_name:
            c.full_name = full_name
        if telegram_id and not c.telegram_id:
            c.telegram_id = telegram_id
        db.commit()
        return c
    c = Customer(clinic_id=clinic_id, phone=phone,
                 full_name=full_name or "Unnamed customer",
                 telegram_id=telegram_id)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


def search(db: Session, clinic_id: str, q: str | None = None,
           offset: int = 0, limit: int = 20) -> tuple[list[Customer], int]:
    query = db.query(Customer).filter_by(clinic_id=clinic_id)
    if q:
        like = f"%{q}%"
        query = query.filter(Customer.full_name.ilike(like) | Customer.phone.ilike(like))
    total = query.count()
    return query.order_by(Customer.created_at.desc()).offset(offset).limit(limit).all(), total


def update_customer(db: Session, clinic_id: str, customer_id: str, data: dict) -> Customer:
    c = get_customer(db, clinic_id, customer_id)
    if "phone" in data and data["phone"]:
        data["phone"] = normalize_phone(data["phone"]) or c.phone
    for k, v in data.items():
        if v is not None:
            setattr(c, k, v)
    db.commit()
    db.refresh(c)
    return c


def set_consent(db: Session, clinic_id: str, customer_id: str,
                granted: bool, channel: str, source_text: str | None = None) -> Customer:
    """Marketing messages are only ever sent to customers who granted consent."""
    c = get_customer(db, clinic_id, customer_id)
    c.communication_consent = granted
    c.consent_at = str(__import__("datetime").datetime.now(__import__("datetime").timezone.utc))
    db.add(ConsentLog(clinic_id=clinic_id, customer_id=c.id, granted=granted,
                      channel=channel, source_text=source_text))
    db.commit()
    db.refresh(c)
    return c


# ---------- leads ----------

def create_lead(db: Session, clinic_id: str, source_channel: str,
                customer_id: str | None = None, interest: str | None = None) -> Lead:
    lead = Lead(clinic_id=clinic_id, customer_id=customer_id,
                source_channel=source_channel, interest=interest)
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


def list_leads(db: Session, clinic_id: str, status: str | None = None,
               offset: int = 0, limit: int = 50) -> list[Lead]:
    q = db.query(Lead).filter_by(clinic_id=clinic_id)
    if status:
        q = q.filter_by(status=status)
    return q.order_by(Lead.created_at.desc()).offset(offset).limit(limit).all()
