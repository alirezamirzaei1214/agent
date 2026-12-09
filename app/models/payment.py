"""Payments and receipts — a receipt image alone never confirms a payment."""
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseModel, ClinicMixin


class Payment(BaseModel, ClinicMixin):
    __tablename__ = "payments"

    appointment_id: Mapped[str] = mapped_column(ForeignKey("appointments.id"), index=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    clinic_id: Mapped[str] = mapped_column(String(36), index=True)
    amount: Mapped[int] = mapped_column(Integer)  # minor units
    status: Mapped[str] = mapped_column(String(30), default="pending", index=True)
    method: Mapped[str] = mapped_column(String(30))  # gateway / receipt_image / in_person
    gateway_ref: Mapped[str | None] = mapped_column(String(64), index=True)  # tracking number / RRN
    receipt_image_url: Mapped[str | None] = mapped_column(String(500))
    ocr_result: Mapped[str | None] = mapped_column(String(255))   # OCR text from the receipt image
    verified_by: Mapped[str | None] = mapped_column(String(64))   # gateway or verifying username
    verified_at: Mapped[str | None] = mapped_column(String(30))
    reject_reason: Mapped[str | None] = mapped_column(String(255))
