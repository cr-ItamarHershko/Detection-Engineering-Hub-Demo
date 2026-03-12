"""
Audit logging service.

The caller is responsible for committing the transaction.
This service only adds the log entry to the session.
"""

from sqlalchemy.orm import Session

from app.models.models import AuditLog


def log_action(
    db: Session,
    action: str,
    entity_type: str | None = None,
    entity_id: int | None = None,
    actor: str | None = None,
    details: dict | None = None,
) -> AuditLog:
    """Add an audit log entry to the current session (does not commit)."""
    entry = AuditLog(
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        actor=actor,
        details=details or {},
    )
    db.add(entry)
    return entry
