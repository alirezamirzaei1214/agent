"""Channel management endpoints: list health, widget snippet."""
import os

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.connectors import health as connectors_health
from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User

router = APIRouter(prefix="/channels", tags=["channels"])


@router.get("/status")
def status(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return connectors_health.channel_status()


@router.get("/widget-snippet")
def widget_snippet(user: User = Depends(get_current_user)):
    base = os.getenv("PUBLIC_BASE_URL", "http://localhost:8000")
    snippet = (f'<script src="{base}/static/widget.js" '
               f'data-clinic="{user.clinic_id}" data-url="{base}"></script>')
    return {"snippet": snippet}
