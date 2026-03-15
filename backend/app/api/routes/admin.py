"""
Admin/config API — engines and repositories management.

Requires admin role for all operations.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import require_role, get_current_user
from app.models.models import Engine, Repository, User, UserRole
from app.schemas.schemas import EngineOut, EngineCreate, RepositoryOut, RepositoryCreate

router = APIRouter()


# --- Engines ---
@router.get("/engines", response_model=list[EngineOut])
def list_engines(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.ADMIN))):
    return db.query(Engine).all()


@router.post("/engines", response_model=EngineOut)
def create_engine(data: EngineCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.ADMIN))):
    engine = Engine(**data.model_dump())
    db.add(engine)
    db.commit()
    db.refresh(engine)
    return engine


# --- Repositories ---
@router.get("/repositories", response_model=list[RepositoryOut])
def list_repositories(db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.ADMIN))):
    return db.query(Repository).all()


@router.post("/repositories", response_model=RepositoryOut)
def create_repository(data: RepositoryCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.ADMIN))):
    repo = Repository(**data.model_dump())
    db.add(repo)
    db.commit()
    db.refresh(repo)
    return repo
