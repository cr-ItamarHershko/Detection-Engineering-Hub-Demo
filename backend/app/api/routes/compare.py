"""Compare two releases."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.auth import get_current_user
from app.models.models import Release, User
from app.schemas.schemas import CompareResult, ReleaseSummaryOut, ReleaseItemOut

router = APIRouter()


@router.get("/{release_a_id}/{release_b_id}", response_model=CompareResult)
def compare_releases(
    release_a_id: int,
    release_b_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ra = db.query(Release).filter(Release.id == release_a_id).first()
    rb = db.query(Release).filter(Release.id == release_b_id).first()
    if not ra or not rb:
        raise HTTPException(status_code=404, detail="One or both releases not found")

    items_a = {item.rule_name: item for item in ra.items}
    items_b = {item.rule_name: item for item in rb.items}

    added = []
    removed = []
    modified = []

    for name, item in items_b.items():
        if name not in items_a:
            added.append(item)
        elif item.content_hash != items_a[name].content_hash:
            modified.append({
                "rule_name": name,
                "old_hash": items_a[name].content_hash,
                "new_hash": item.content_hash,
                "format": item.rule_format.value if item.rule_format else None,
            })

    for name, item in items_a.items():
        if name not in items_b:
            removed.append(item)

    summary = (
        f"Comparing v{ra.version} → v{rb.version}: "
        f"+{len(added)} added, ~{len(modified)} modified, -{len(removed)} removed"
    )

    return CompareResult(
        release_a=ReleaseSummaryOut(
            id=ra.id, version=ra.version, release_type=ra.release_type,
            status=ra.status, created_by=ra.created_by, created_at=ra.created_at,
            item_count=len(ra.items), jira_epic_key=ra.jira_epic_key,
        ),
        release_b=ReleaseSummaryOut(
            id=rb.id, version=rb.version, release_type=rb.release_type,
            status=rb.status, created_by=rb.created_by, created_at=rb.created_at,
            item_count=len(rb.items), jira_epic_key=rb.jira_epic_key,
        ),
        added=added,
        removed=removed,
        modified=modified,
        summary=summary,
    )
