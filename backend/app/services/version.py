"""
Version proposal service.
Computes the next version based on release type and history.
"""

import re
from datetime import datetime

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.models.models import Release, ReleaseType


def get_latest_version(db: Session, engine_id: int | None = None) -> str | None:
    """Get the latest version string from the database."""
    query = db.query(Release.version).order_by(desc(Release.created_at))
    if engine_id:
        query = query.filter(Release.engine_id == engine_id)
    result = query.first()
    return result[0] if result else None


def parse_version(version: str) -> tuple[int, int, int]:
    """Parse semver-like version string. Returns (major, minor, patch)."""
    match = re.match(r"v?(\d+)\.(\d+)\.(\d+)", version)
    if match:
        return int(match.group(1)), int(match.group(2)), int(match.group(3))
    return 0, 0, 0


def propose_version(
    db: Session,
    release_type: ReleaseType,
    engine_id: int | None = None,
) -> dict:
    """Propose a next version based on release type."""
    current = get_latest_version(db, engine_id)

    if current is None:
        proposed = "1.0.0"
        reasoning = "No previous releases found. Starting at 1.0.0."
    else:
        major, minor, patch = parse_version(current)
        if release_type == ReleaseType.SPRINT:
            proposed = f"{major}.{minor + 1}.0"
            reasoning = f"Sprint release: minor bump from {current}"
        else:  # HOT_FIX
            proposed = f"{major}.{minor}.{patch + 1}"
            reasoning = f"Hot fix release: patch bump from {current}"

    return {
        "current_version": current,
        "proposed_version": proposed,
        "release_type": release_type,
        "reasoning": reasoning,
    }
