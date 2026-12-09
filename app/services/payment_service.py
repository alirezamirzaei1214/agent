"""Deposits and receipts. HARD RULE: a receipt image alone NEVER confirms a payment —
only the gateway or a human does. Final booking confirmation checks this."""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.constants import PaymentMethod, PaymentStatus
from app.core.errors import NotFound, ValidationFailed
from app.models.appointment import Appointment
from app.models.payment import Payment


def get_payment(db: Session, clinic_id: str, payment_id: str) -> Payment:
    p = db.get(Payment, payment_id)
    if not p or p.clinic_id != clinic_id:
        raise NotFound("Payment")
    return p


def list_payments(db: Session, clinic_id: str, status: str | None = None,
                  offset: int = 0, limit: int = 50) -> tuple[list[Payment], int]:
    q = db.query(Payment).filter_by(clinic_id=clinic_id)
    if status:
        q = q.filter_by(status=status)
    total = q.count()
    return q.order_by(Payment.created_at.desc()).offset(offset).limit(limit).all(), total


def record_payment(db: Session, clinic_id: str, appointment_id: str,
                   amount: int, method: str, gateway_ref: str | None = None,
                   receipt_image_url: str | None = None) -> Payment:
    a = db.get(Appointment, appointment_id)
    if not a or a.clinic_id != clinic_id:
        raise NotFound("Appointment")
    if amount <= 0:
        raise ValidationFailed("Amount must be positive")
    if method not in (PaymentMethod.GATEWAY, PaymentMethod.RECEIPT_IMAGE, PaymentMethod.IN_PERSON):
        raise ValidationFailed("Unknown payment method")
    p = Payment(clinic_id=clinic_id, appointment_id=appointment_id,
                customer_id=a.customer_id, amount=amount, method=method,
                status=PaymentStatus.PENDING, gateway_ref=gateway_ref,
                receipt_image_url=receipt_image_url)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


def verify_by_gateway(db: Session, clinic_id: str, payment_id: str,
                      gateway_ref: str) -> Payment:
    """Gateway inquiry says the transaction exists -> verified."""
    p = get_payment(db, clinic_id, payment_id)
    if p.status == PaymentStatus.GATEWAY_VERIFIED:
        return p  # idempotent
    if p.status == PaymentStatus.REJECTED:
        raise ValidationFailed("This payment was already rejected")
    p.status = PaymentStatus.GATEWAY_VERIFIED
    p.gateway_ref = gateway_ref
    p.verified_by = "gateway"
    p.verified_at = datetime.now(timezone.utc).isoformat()
    db.commit()
    db.refresh(p)
    return p


def manual_decision(db: Session, clinic_id: str, payment_id: str,
                    approve: bool, decided_by: str,
                    reason: str | None = None) -> Payment:
    """A human looks at the receipt/in-person payment and approves or rejects."""
    p = get_payment(db, clinic_id, payment_id)
    if p.status in (PaymentStatus.GATEWAY_VERIFIED, PaymentStatus.MANUAL_VERIFIED):
        return p  # idempotent
    if not approve and not reason:
        raise ValidationFailed("A reason is required to reject a payment")
    p.status = PaymentStatus.MANUAL_VERIFIED if approve else PaymentStatus.REJECTED
    p.verified_by = decided_by
    p.verified_at = datetime.now(timezone.utc).isoformat()
    p.reject_reason = None if approve else (reason or "")[:250]
    db.commit()
    db.refresh(p)
    return p


def confirmed_payment_for(db: Session, clinic_id: str, appointment_id: str) -> Payment | None:
    p = db.query(Payment).filter(
        Payment.clinic_id == clinic_id,
        Payment.appointment_id == appointment_id,
        Payment.status.in_([PaymentStatus.GATEWAY_VERIFIED, PaymentStatus.MANUAL_VERIFIED]),
    ).first()
    return p
