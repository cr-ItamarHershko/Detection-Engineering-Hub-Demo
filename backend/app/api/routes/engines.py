"""
Public engines API — readable by any authenticated user.
Admin-only create/update operations stay in admin.py.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.models import Engine, User
from app.schemas.schemas import EngineOut

router = APIRouter()


@router.get("", response_model=list[EngineOut])
def list_engines_public(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all engines — accessible to any authenticated user."""
    return db.query(Engine).all()
