"""Booking and payment schemas."""
from pydantic import BaseModel, Field


class SlotOut(BaseModel):
    start_at: str  # ISO UTC
    end_at: str
    specialist_id: str
    specialist_name: str | None = None


class AvailabilityQuery(BaseModel):
    service_id: str
    specialist_id: str | None = None
    date_from: str  # ISO
    date_to: str


class TempBookingIn(BaseModel):
    customer_id: str
    service_id: str
    specialist_id: str
    start_at: str  # ISO UTC
    source_channel: str | None = "panel"


class BookingOut(BaseModel):
    id: str
    status: str
    start_at: str
    end_at: str
    price_amount: int
    deposit_amount: int
    expires_at: str | None = None


class ConfirmBookingIn(BaseModel):
    payment_id: str | None = None  # verified payment; None means no deposit required


class PaymentIn(BaseModel):
    appointment_id: str
    amount: int = Field(..., ge=0)
    method: str = "gateway"   # gateway | receipt_image | in_person
    gateway_ref: str | None = None
    receipt_image_url: str | None = None


class PaymentDecisionIn(BaseModel):
    approve: bool
    reason: str | None = None  # mandatory on reject
