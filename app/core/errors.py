"""Standard project errors — all carry a machine-readable code."""
from fastapi import HTTPException, status


class AppError(HTTPException):
    def __init__(self, code: str, message: str, status_code: int = 400):
        super().__init__(status_code=status_code, detail={"code": code, "message": message})


class NotFound(AppError):
    def __init__(self, entity: str):
        super().__init__("not_found", f"{entity} not found", status.HTTP_404_NOT_FOUND)


class PermissionDenied(AppError):
    def __init__(self, message: str = "Permission denied"):
        super().__init__("permission_denied", message, status.HTTP_403_FORBIDDEN)


class ValidationFailed(AppError):
    def __init__(self, message: str):
        super().__init__("validation_failed", message)


class SlotUnavailable(AppError):
    def __init__(self):
        super().__init__("slot_unavailable", "This slot is no longer available")


class PaymentNotVerified(AppError):
    def __init__(self):
        super().__init__("payment_not_verified", "Payment has not been verified yet")
