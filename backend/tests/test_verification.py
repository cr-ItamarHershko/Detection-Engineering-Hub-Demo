"""Tests for commit verification service.

CRITICAL: Verifies the platform NEVER runs git commit/push.
"""

import inspect

from app.services.verification import (
    validate_commit_hash,
    validate_confirmed_by,
    verify_and_confirm,
    StubGitProvider,
    VerificationMethod,
)
from app.models.models import Release, ReleaseType, ReleaseStatus, PublishConfirmation


class TestValidateCommitHash:
    def test_valid_short_hash(self):
        ok, msg = validate_commit_hash("abcdef0")
        assert ok

    def test_valid_full_hash(self):
        ok, msg = validate_commit_hash("a" * 40)
        assert ok

    def test_too_short(self):
        ok, msg = validate_commit_hash("abc")
        assert not ok

    def test_non_hex(self):
        ok, msg = validate_commit_hash("ghijklm")
        assert not ok

    def test_empty(self):
        ok, msg = validate_commit_hash("")
        assert not ok

    def test_whitespace_only(self):
        ok, msg = validate_commit_hash("   ")
        assert not ok

    def test_mixed_case(self):
        ok, msg = validate_commit_hash("AbCdEf0")
        assert ok


class TestValidateConfirmedBy:
    def test_valid(self):
        ok, msg = validate_confirmed_by("jane.doe")
        assert ok

    def test_empty(self):
        ok, msg = validate_confirmed_by("")
        assert not ok

    def test_too_short(self):
        ok, msg = validate_confirmed_by("a")
        assert not ok

    def test_whitespace_only(self):
        ok, msg = validate_confirmed_by("   ")
        assert not ok


class TestStubGitProvider:
    def test_returns_unknown(self):
        provider = StubGitProvider()
        result = provider.verify_commit_exists("abc1234")
        assert result["exists"] is None  # Unknown, not confirmed


class TestVerifyAndConfirm:
    def test_release_not_found(self, db_session):
        result = verify_and_confirm(db_session, 999, "abcdef0", "user")
        assert not result["verified"]
        assert "not found" in result["details"]["error"]

    def test_invalid_hash(self, db_session):
        release = Release(
            version="1.0.0", release_type=ReleaseType.SPRINT,
            status=ReleaseStatus.PENDING_PUBLISH, created_by="test",
        )
        db_session.add(release)
        db_session.commit()

        result = verify_and_confirm(db_session, release.id, "XYZ", "user")
        assert not result["verified"]

    def test_already_published(self, db_session):
        release = Release(
            version="1.0.0", release_type=ReleaseType.SPRINT,
            status=ReleaseStatus.PUBLISHED, created_by="test",
        )
        db_session.add(release)
        db_session.commit()

        result = verify_and_confirm(db_session, release.id, "abcdef0", "user")
        assert not result["verified"]
        assert "already published" in result["details"]["error"]

    def test_wrong_status(self, db_session):
        release = Release(
            version="1.0.0", release_type=ReleaseType.SPRINT,
            status=ReleaseStatus.DRAFT, created_by="test",
        )
        db_session.add(release)
        db_session.commit()

        result = verify_and_confirm(db_session, release.id, "abcdef0", "user")
        assert not result["verified"]
        assert "pending_publish" in result["details"]["error"]

    def test_successful_confirmation(self, db_session):
        release = Release(
            version="1.0.0", release_type=ReleaseType.SPRINT,
            status=ReleaseStatus.PENDING_PUBLISH, created_by="test",
        )
        db_session.add(release)
        db_session.commit()

        result = verify_and_confirm(db_session, release.id, "abcdef0123456", "jane.doe")
        db_session.commit()  # caller commits

        assert result["verified"]
        assert result["commit_hash"] == "abcdef0123456"
        assert result["details"]["confirmed_by"] == "jane.doe"
        assert result["details"]["verification_method"] == VerificationMethod.FORMAT_ONLY.value

        # Check release status updated
        db_session.refresh(release)
        assert release.status == ReleaseStatus.PUBLISHED

        # Check confirmation record exists
        conf = db_session.query(PublishConfirmation).filter_by(release_id=release.id).first()
        assert conf is not None
        assert conf.commit_hash == "abcdef0123456"

    def test_duplicate_confirmation_rejected(self, db_session):
        release = Release(
            version="1.0.0", release_type=ReleaseType.SPRINT,
            status=ReleaseStatus.PENDING_PUBLISH, created_by="test",
        )
        db_session.add(release)
        db_session.commit()

        result1 = verify_and_confirm(db_session, release.id, "abcdef0123456", "user1")
        db_session.commit()
        assert result1["verified"]

        result2 = verify_and_confirm(db_session, release.id, "1234567890abc", "user2")
        assert not result2["verified"]
        assert "already published" in result2["details"]["error"].lower()

    def test_empty_confirmed_by_rejected(self, db_session):
        release = Release(
            version="1.0.0", release_type=ReleaseType.SPRINT,
            status=ReleaseStatus.PENDING_PUBLISH, created_by="test",
        )
        db_session.add(release)
        db_session.commit()

        result = verify_and_confirm(db_session, release.id, "abcdef0", "")
        assert not result["verified"]


class TestVerificationModuleNoGitExecution:
    """Verify the verification module has no subprocess or git execution."""

    def test_no_dangerous_imports(self):
        import app.services.verification as mod
        source = inspect.getsource(mod)
        assert "subprocess" not in source
        assert "os.system" not in source
        assert "os.popen" not in source
        assert "Popen" not in source

    def test_audit_log_records_human_ownership(self, db_session):
        """Audit log must explicitly state the human owns the commit."""
        release = Release(
            version="1.0.0", release_type=ReleaseType.SPRINT,
            status=ReleaseStatus.PENDING_PUBLISH, created_by="test",
        )
        db_session.add(release)
        db_session.commit()

        verify_and_confirm(db_session, release.id, "abcdef0123456", "human_user")
        db_session.commit()

        from app.models.models import AuditLog
        log = db_session.query(AuditLog).filter_by(
            action="publish_confirmed", entity_id=release.id
        ).first()
        assert log is not None
        assert log.actor == "human_user"
        assert "NOT execute git" in log.details.get("note", "")
