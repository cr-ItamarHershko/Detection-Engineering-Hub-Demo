"""Statistics service — aggregates for releases, rules, contributors."""

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.models import Release, ReleaseItem, ReleaseStatus, ReleaseType, RuleFormat


def get_overview(db: Session, months: int = 12) -> dict[str, Any]:
    cutoff = datetime.utcnow() - timedelta(days=months * 30)
    releases = db.query(Release).filter(Release.created_at >= cutoff).all()
    published = [r for r in releases if r.status == ReleaseStatus.PUBLISHED]

    total_rules = sum(len(r.items) for r in published)
    contributors = set(r.created_by for r in releases if r.created_by)

    return {
        "total_releases": len(releases),
        "total_rules": total_rules,
        "contributors_count": len(contributors),
        "published_releases": len(published),
    }


def get_rules_over_time(db: Session, months: int = 12) -> list[dict[str, Any]]:
    cutoff = datetime.utcnow() - timedelta(days=months * 30)
    releases = (
        db.query(Release)
        .filter(Release.created_at >= cutoff, Release.status == ReleaseStatus.PUBLISHED)
        .all()
    )

    by_month: dict[str, int] = defaultdict(int)
    for r in releases:
        key = r.created_at.strftime("%Y-%m") if r.created_at else ""
        if key:
            by_month[key] += len(r.items)

    sorted_keys = sorted(by_month.keys())
    return [{"period": k, "count": by_month[k]} for k in sorted_keys]


def get_by_format(db: Session, months: int = 12) -> list[dict[str, Any]]:
    cutoff = datetime.utcnow() - timedelta(days=months * 30)
    items = (
        db.query(ReleaseItem.rule_format, func.count(ReleaseItem.id))
        .join(Release)
        .filter(
            Release.created_at >= cutoff,
            Release.status == ReleaseStatus.PUBLISHED,
        )
        .group_by(ReleaseItem.rule_format)
        .all()
    )
    return [{"format": str(f.value), "count": c} for f, c in items]


def get_by_type(db: Session, months: int = 12) -> list[dict[str, Any]]:
    cutoff = datetime.utcnow() - timedelta(days=months * 30)
    rows = (
        db.query(Release.release_type, func.count(Release.id))
        .filter(Release.created_at >= cutoff)
        .group_by(Release.release_type)
        .all()
    )
    return [{"type": str(t.value), "count": c} for t, c in rows]


def get_by_status(db: Session, months: int = 12) -> list[dict[str, Any]]:
    cutoff = datetime.utcnow() - timedelta(days=months * 30)
    rows = (
        db.query(Release.status, func.count(Release.id))
        .filter(Release.created_at >= cutoff)
        .group_by(Release.status)
        .all()
    )
    return [{"status": str(s.value), "count": c} for s, c in rows]


def get_by_engine(db: Session, days: int = 30) -> list[dict[str, Any]]:
    """Releases grouped by engine name for the given lookback window (default = ~1 sprint)."""
    from app.models.models import Engine
    cutoff = datetime.utcnow() - timedelta(days=days)
    rows = (
        db.query(Engine.name, func.count(Release.id))
        .outerjoin(Release, Release.engine_id == Engine.id)
        .filter(Release.created_at >= cutoff)
        .group_by(Engine.name)
        .all()
    )
    # Also count releases with no engine assigned
    no_engine_count = (
        db.query(func.count(Release.id))
        .filter(Release.engine_id == None, Release.created_at >= cutoff)  # noqa: E711
        .scalar()
    )
    result = [{"engine": name or "Unknown", "count": c} for name, c in rows]
    if no_engine_count:
        result.append({"engine": "Unassigned", "count": no_engine_count})
    return result


def get_contributors(db: Session, months: int = 12, limit: int = 20) -> list[dict[str, Any]]:
    cutoff = datetime.utcnow() - timedelta(days=months * 30)
    releases = db.query(Release).filter(Release.created_at >= cutoff).all()

    by_user: dict[str, tuple[int, datetime | None]] = {}
    for r in releases:
        if not r.created_by:
            continue
        count, last = by_user.get(r.created_by, (0, None))
        by_user[r.created_by] = (count + 1, max(r.created_at, last) if last else r.created_at)

    sorted_users = sorted(by_user.items(), key=lambda x: -x[1][0])[:limit]
    return [
        {
            "created_by": u,
            "count": c,
            "last_activity": last.isoformat() if last else None,
        }
        for u, (c, last) in sorted_users
    ]
