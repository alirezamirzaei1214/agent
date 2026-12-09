"""Record payments and manual verification (front desk / manager)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_roles
from app.db.session import get_db
from app.models.user import User
from app.schemas.booking import PaymentDecisionIn, PaymentIn
from app.services import audit_service, payment_service

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("")
def record(body: PaymentIn, user: User = Depends(get_current_user),
           db: Session = Depends(get_db)):
    p = payment_service.record_payment(db, user.clinic_id, body.appointment_id,
                                       body.amount, body.method,
                                       body.gateway_ref, body.receipt_image_url)
    return {"id": p.id, "status": p.status}


@router.get("")
def list_payments(status: str | None = None, page: int = 1, size: int = 20,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items, total = payment_service.list_payments(db, user.clinic_id, status,
                                                 offset=(page - 1) * size, limit=size)
    return {"total": total, "page": page, "size": size,
            "items": [{"id": p.id, "appointment_id": p.appointment_id, "amount": p.amount,
                       "status": p.status, "method": p.method, "gateway_ref": p.gateway_ref,
                       "receipt_image_url": p.receipt_image_url} for p in items]}


@router.post("/{payment_id}/gateway-verify")
def gateway_verify(payment_id: str, gateway_ref: str,
                   user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    from app.integrations import payment_gateway
    result = payment_gateway.inquiry(gateway_ref)
    if not result.get("found"):
        from app.core.errors import ValidationFailed
        raise ValidationFailed("Gateway could not find this transaction")
    p = payment_service.verify_by_gateway(db, user.clinic_id, payment_id,
                                          result["gateway_ref"])
    return {"id": p.id, "status": p.status}


@router.post("/{payment_id}/decision")
def manual_decision(payment_id: str, body: PaymentDecisionIn,
                    user: User = Depends(require_roles("owner", "manager", "reception")),
                    db: Session = Depends(get_db)):
    p = payment_service.manual_decision(db, user.clinic_id, payment_id,
                                        body.approve, user.username, body.reason)
    audit_service.log_change(db, user.clinic_id, user.username,
                             "approve_payment" if body.approve else "reject_payment",
                             "payment", p.id, after={"status": p.status}, reason=body.reason)
    return {"id": p.id, "status": p.status}
