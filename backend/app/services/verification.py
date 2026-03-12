"""
Commit verification service.

CRITICAL: This service does NOT run git commands.
It validates the format and optionally checks via external API/webhook.

Verification methods:
  - FORMAT_ONLY: commit hash passes regex validation (7-64 hex chars)
  - PROVIDER_CONFIRMED: external git provider API confirmed commit exists
  - PROVIDER_UNAVAILABLE: external check was attempted but provider was unreachable
  - PROVIDER_MISMATCH: provider responded but commit hash was not found on remote

Verification statuses (derived, not persisted as enum — stored in verification_details JSON):
  - not_submitted: no confirmation record exists yet
  - submitted: hash received, verification pending
  - format_valid: hash passes format validation, provider not available
  - provider_confirmed: hash confirmed on remote
  - provider_unavailable: provider unreachable, accepted on format
  - provider_mismatch: hash not found on remote — rejected
  - failed: validation or state check failed

The caller is responsible for committing the transaction.
"""

import enum
import re
from abc import ABC, abstractmethod
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.models import PublishConfirmation, Release, ReleaseStatus, AuditLog


class VerificationMethod(str, enum.Enum):
    FORMAT_ONLY = "format_only"
    PROVIDER_CONFIRMED = "provider_confirmed"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    PROVIDER_MISMATCH = "provider_mismatch"


class VerificationOutcome(str, enum.Enum):
    """Derived verification outcome — stored in verification_details for UI consumption."""
    ACCEPTED_FORMAT = "accepted_format_only"
    ACCEPTED_PROVIDER = "accepted_provider_confirmed"
    REJECTED_MISMATCH = "rejected_provider_mismatch"
    REJECTED_VALIDATION = "rejected_validation_failed"
    REJECTED_STATE = "rejected_invalid_state"


# --- Git provider adapter interface ---

class GitProviderAdapter(ABC):
    """Abstract adapter for verifying commits against a git hosting provider."""

    @abstractmethod
    def verify_commit_exists(self, commit_hash: str, repo_url: str | None = None) -> dict:
        """
        Check if a commit exists on the remote.
        Returns {"exists": bool | None, "details": dict}.
        Must NOT execute git commit or git push.
        """
        ...


class StubGitProvider(GitProviderAdapter):
    """Stub provider — always returns unavailable. Safe default."""

    def verify_commit_exists(self, commit_hash: str, repo_url: str | None = None) -> dict:
        return {
            "exists": None,  # Unknown — provider not configured
            "details": {
                "provider": "stub",
                "method": VerificationMethod.PROVIDER_UNAVAILABLE.value,
                "message": "No git provider configured. Accepting format-validated hash.",
                "stub": True,
            },
        }


# TODO: Implement real providers:
# class GitHubAdapter(GitProviderAdapter):
#     def __init__(self, token: str):
#         self.token = token
#
#     def verify_commit_exists(self, commit_hash: str, repo_url: str | None = None) -> dict:
#         # GET https://api.github.com/repos/{owner}/{repo}/git/commits/{hash}
#         # Must NOT run git commit or git push.
#         # Return {"exists": True/False, "details": {"provider": "github", ...}}
#         ...


# Global provider instance — swap for real implementation via config
_provider: GitProviderAdapter = StubGitProvider()


def get_provider() -> GitProviderAdapter:
    return _provider


def set_provider(provider: GitProviderAdapter) -> None:
    global _provider
    _provider = provider


# --- Validation ---

def validate_commit_hash(commit_hash: str) -> tuple[bool, str]:
    """Validate commit hash format (7-64 hex chars)."""
    if not commit_hash or not commit_hash.strip():
        return False, "Commit hash is required."
    cleaned = commit_hash.strip().lower()
    if not re.match(r"^[0-9a-f]{7,64}$", cleaned):
        return False, "Invalid commit hash format. Must be 7-64 hexadecimal characters."
    return True, "Valid format"


def validate_confirmed_by(confirmed_by: str) -> tuple[bool, str]:
    """Validate that confirmed_by is a non-empty identifier."""
    if not confirmed_by or not confirmed_by.strip():
        return False, "Confirmed-by identity is required."
    if len(confirmed_by.strip()) < 2:
        return False, "Confirmed-by must be at least 2 characters."
    return True, "Valid"


def _build_failure_details(error: str, outcome: VerificationOutcome, **extra) -> dict:
    """Build standardized failure details dict."""
    return {
        "error": error,
        "outcome": outcome.value,
        "trust_boundary": "Platform does NOT execute git commit or git push.",
        **extra,
    }


# --- Core verification flow ---

def verify_and_confirm(
    db: Session,
    release_id: int,
    commit_hash: str,
    confirmed_by: str,
) -> dict:
    """
    Record a publish confirmation for a release.
    Validates hash format, optionally checks provider, persists confirmation.

    Does NOT commit the transaction — the caller must commit.
    """
    now_utc = datetime.now(timezone.utc).isoformat()

    # Validate inputs
    valid, msg = validate_confirmed_by(confirmed_by)
    if not valid:
        return {
            "verified": False,
            "commit_hash": commit_hash,
            "details": _build_failure_details(msg, VerificationOutcome.REJECTED_VALIDATION),
        }

    valid, msg = validate_commit_hash(commit_hash)
    if not valid:
        return {
            "verified": False,
            "commit_hash": commit_hash,
            "details": _build_failure_details(msg, VerificationOutcome.REJECTED_VALIDATION),
        }

    cleaned_hash = commit_hash.strip().lower()

    # Check release exists and is in correct state
    release = db.query(Release).filter(Release.id == release_id).first()
    if not release:
        return {
            "verified": False,
            "commit_hash": cleaned_hash,
            "details": _build_failure_details("Release not found", VerificationOutcome.REJECTED_STATE),
        }

    if release.status == ReleaseStatus.PUBLISHED:
        return {
            "verified": False,
            "commit_hash": cleaned_hash,
            "details": _build_failure_details("Release already published", VerificationOutcome.REJECTED_STATE),
        }

    if release.status != ReleaseStatus.PENDING_PUBLISH:
        return {
            "verified": False,
            "commit_hash": cleaned_hash,
            "details": _build_failure_details(
                f"Release is in '{release.status.value}' state. Only 'pending_publish' releases can be confirmed.",
                VerificationOutcome.REJECTED_STATE,
            ),
        }

    # Check for existing confirmation (idempotency guard)
    existing = db.query(PublishConfirmation).filter(
        PublishConfirmation.release_id == release_id
    ).first()
    if existing:
        return {
            "verified": False,
            "commit_hash": cleaned_hash,
            "details": _build_failure_details(
                "A publish confirmation already exists for this release.",
                VerificationOutcome.REJECTED_STATE,
            ),
        }

    # Attempt provider verification
    provider = get_provider()
    provider_result = provider.verify_commit_exists(cleaned_hash)
    provider_details = provider_result.get("details", {})

    if provider_result["exists"] is True:
        method = VerificationMethod.PROVIDER_CONFIRMED
        outcome = VerificationOutcome.ACCEPTED_PROVIDER
    elif provider_result["exists"] is False:
        method = VerificationMethod.PROVIDER_MISMATCH
        # Rejected — hash not found on remote
        return {
            "verified": False,
            "commit_hash": cleaned_hash,
            "details": _build_failure_details(
                "Commit hash not found on remote repository.",
                VerificationOutcome.REJECTED_MISMATCH,
                verification_method=method.value,
                provider=provider_details.get("provider", "unknown"),
            ),
        }
    else:
        # Provider unavailable — fall back to format-only
        method = VerificationMethod.FORMAT_ONLY
        outcome = VerificationOutcome.ACCEPTED_FORMAT

    # Create publish confirmation with structured verification record
    confirmation = PublishConfirmation(
        release_id=release_id,
        commit_hash=cleaned_hash,
        confirmed_by=confirmed_by.strip(),
        verified=True,
        verification_details={
            "method": method.value,
            "outcome": outcome.value,
            "submitted_at": now_utc,
            "submitted_by": confirmed_by.strip(),
            "hash_length": len(cleaned_hash),
            "provider": provider_details.get("provider", "stub"),
            "provider_stub": provider_details.get("stub", True),
            "provider_message": provider_details.get("message", ""),
            "trust_boundary": "Commit was performed manually by the user. Platform did NOT execute git commit or git push.",
        },
    )
    db.add(confirmation)

    # Update release status
    release.status = ReleaseStatus.PUBLISHED

    # Audit log — hash submission event
    db.add(AuditLog(
        action="commit_hash_submitted",
        entity_type="release",
        entity_id=release_id,
        actor=confirmed_by.strip(),
        details={
            "commit_hash": cleaned_hash,
            "version": release.version,
            "hash_length": len(cleaned_hash),
        },
    ))

    # Audit log — verification result event
    db.add(AuditLog(
        action="verification_completed",
        entity_type="release",
        entity_id=release_id,
        actor=confirmed_by.strip(),
        details={
            "commit_hash": cleaned_hash,
            "version": release.version,
            "verification_method": method.value,
            "outcome": outcome.value,
            "provider": provider_details.get("provider", "stub"),
            "provider_stub": provider_details.get("stub", True),
        },
    ))

    # Audit log — publish confirmed
    db.add(AuditLog(
        action="publish_confirmed",
        entity_type="release",
        entity_id=release_id,
        actor=confirmed_by.strip(),
        details={
            "commit_hash": cleaned_hash,
            "version": release.version,
            "verification_method": method.value,
            "outcome": outcome.value,
            "trust_boundary": "Commit was performed manually by the user. Platform did NOT execute git commit or git push.",
        },
    ))

    return {
        "verified": True,
        "commit_hash": cleaned_hash,
        "details": {
            "release_id": release_id,
            "version": release.version,
            "confirmed_by": confirmed_by.strip(),
            "verification_method": method.value,
            "outcome": outcome.value,
            "provider": provider_details.get("provider", "stub"),
            "provider_stub": provider_details.get("stub", True),
        },
    }
