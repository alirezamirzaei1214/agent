from pydantic import BaseModel, Field, field_validator

from app.core.text_utils import normalize_phone


class CustomerIn(BaseModel):
    full_name: str
    phone: str
    email: str | None = None
    birth_date: str | None = None
    notes: str | None = None
    communication_consent: bool = False

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        p = normalize_phone(v)
        if not p:
            raise ValueError("Invalid phone number")
        return p


class CustomerOut(BaseModel):
    id: str
    full_name: str
    phone: str
    email: str | None = None
    communication_consent: bool
    tags: list = []
