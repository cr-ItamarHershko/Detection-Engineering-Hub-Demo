"""Release history API — at least 6 months of data."""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.models import Release, AuditLog, User
from app.schemas.schemas import HistoryEntry, AuditLogOut

router = APIRouter()


@router.get("/releases", response_model=list[HistoryEntry])
def get_release_history(
    months: int = Query(6, ge=1, le=24),
    engine_id: int | None = None,
    release_type: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get release history for at least the specified number of months."""
    cutoff = datetime.utcnow() - timedelta(days=months * 30)
    query = db.query(Release).filter(Release.created_at >= cutoff)

    if engine_id:
        query = query.filter(Release.engine_id == engine_id)
    if release_type:
        query = query.filter(Release.release_type == release_type)

    releases = query.order_by(desc(Release.created_at)).all()
    return [
        HistoryEntry(
            id=r.id,
            version=r.version,
            release_type=r.release_type,
            status=r.status,
            created_by=r.created_by,
            created_at=r.created_at,
            item_count=len(r.items),
            jira_epic_key=r.jira_epic_key,
        )
        for r in releases
    ]


@router.get("/audit", response_model=list[AuditLogOut])
def get_audit_log(
    limit: int = Query(50, ge=1, le=200),
    entity_type: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(AuditLog)
    if entity_type:
        query = query.filter(AuditLog.entity_type == entity_type)
    return query.order_by(desc(AuditLog.created_at)).limit(limit).all()
