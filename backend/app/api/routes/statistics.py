"""Statistics API — overview, rules over time, by format/type/status/engine, contributors."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.models import User
from app.services.statistics import (
    get_overview,
    get_rules_over_time,
    get_by_format,
    get_by_type,
    get_by_status,
    get_by_engine,
    get_contributors,
)

router = APIRouter()


@router.get("/overview")
def statistics_overview(
    months: int = Query(12, ge=1, le=60),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_overview(db, months=months)


@router.get("/rules-over-time")
def statistics_rules_over_time(
    months: int = Query(12, ge=1, le=60),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_rules_over_time(db, months=months)


@router.get("/by-format")
def statistics_by_format(
    months: int = Query(12, ge=1, le=60),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_by_format(db, months=months)


@router.get("/by-type")
def statistics_by_type(
    months: int = Query(12, ge=1, le=60),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_by_type(db, months=months)


@router.get("/by-status")
def statistics_by_status(
    months: int = Query(12, ge=1, le=60),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_by_status(db, months=months)


@router.get("/by-engine")
def statistics_by_engine(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Releases per engine. Use days=30 for sprint, days=91 for quarter."""
    return get_by_engine(db, days=days)


@router.get("/contributors")
def statistics_contributors(
    months: int = Query(12, ge=1, le=60),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_contributors(db, months=months, limit=limit)
