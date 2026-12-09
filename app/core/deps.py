"""FastAPI dependencies: database session, current user, role checks."""
from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.errors import PermissionDenied
from app.core.security import decode_token
from app.db.session import get_db


def get_current_user(
    authorization: str | None = Header(None),
    db: Session = Depends(get_db),
):
    from app.models.user import User

    if not authorization or not authorization.startswith("Bearer "):
        raise PermissionDenied("Missing bearer token")
    payload = decode_token(authorization.removeprefix("Bearer ").strip())
    if not payload:
        raise PermissionDenied("Invalid or expired token")
    user = db.get(User, payload["sub"])
    if not user or not user.is_active:
        raise PermissionDenied("User is inactive")
    user.token_clinic_id = payload["clinic_id"]  # prevents clinic spoofing
    return user


def require_roles(*roles: str):
    def checker(user=Depends(get_current_user)):
        if user.role not in roles:
            raise PermissionDenied(f"Requires role: {' or '.join(roles)}")
        return user
    return checker


def ensure_same_clinic(user, clinic_id: str) -> None:
    """Nobody ever sees another clinic's data."""
    if getattr(user, "token_clinic_id", user.clinic_id) != clinic_id:
        raise PermissionDenied("This record belongs to another clinic")
