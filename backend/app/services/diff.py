"""
Diff computation service.
Compares new upload rules against the latest release to compute changes.
"""

from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models.models import Release, ReleaseItem, ReleaseStatus


def compute_diff(
    db: Session,
    new_rules: list[dict],
    engine_id: int | None = None,
) -> dict:
    """Compare new rules against the latest release's items."""
    # Find latest published release
    query = db.query(Release).filter(Release.status == ReleaseStatus.PUBLISHED).order_by(desc(Release.created_at))
    if engine_id:
        query = query.filter(Release.engine_id == engine_id)
    prev_release = query.first()

    if prev_release is None:
        # All rules are new
        entries = [
            {"rule_name": r["rule_name"], "change_type": "added", "details": None}
            for r in new_rules
        ]
        return {
            "previous_version": None,
            "entries": entries,
            "summary": f"Initial release: {len(entries)} new rules",
        }

    # Build lookup from previous release
    prev_items = {item.rule_name: item for item in prev_release.items}
    new_lookup = {r["rule_name"]: r for r in new_rules}

    entries = []

    # Added or modified
    for name, rule in new_lookup.items():
        if name not in prev_items:
            entries.append({"rule_name": name, "change_type": "added", "details": None})
        elif rule.get("content_hash") != prev_items[name].content_hash:
            entries.append({"rule_name": name, "change_type": "modified", "details": "Content changed"})

    # Removed
    for name in prev_items:
        if name not in new_lookup:
            entries.append({"rule_name": name, "change_type": "removed", "details": None})

    added = sum(1 for e in entries if e["change_type"] == "added")
    modified = sum(1 for e in entries if e["change_type"] == "modified")
    removed = sum(1 for e in entries if e["change_type"] == "removed")
    summary = f"vs {prev_release.version}: +{added} added, ~{modified} modified, -{removed} removed"

    return {
        "previous_version": prev_release.version,
        "entries": entries,
        "summary": summary,
    }
