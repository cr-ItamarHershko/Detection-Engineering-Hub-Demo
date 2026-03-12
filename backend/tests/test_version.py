"""Tests for version proposal service."""

from app.services.version import parse_version, propose_version
from app.models.models import Release, ReleaseType


class TestParseVersion:
    def test_standard(self):
        assert parse_version("1.2.3") == (1, 2, 3)

    def test_with_v_prefix(self):
        assert parse_version("v1.2.3") == (1, 2, 3)

    def test_invalid(self):
        assert parse_version("invalid") == (0, 0, 0)

    def test_partial(self):
        assert parse_version("1.2") == (0, 0, 0)


class TestProposeVersion:
    def test_first_release(self, db_session):
        result = propose_version(db_session, ReleaseType.SPRINT)
        assert result["proposed_version"] == "1.0.0"
        assert result["current_version"] is None

    def test_sprint_bump(self, db_session):
        release = Release(
            version="1.2.0",
            release_type=ReleaseType.SPRINT,
            status="published",
            created_by="test",
        )
        db_session.add(release)
        db_session.commit()

        result = propose_version(db_session, ReleaseType.SPRINT)
        assert result["proposed_version"] == "1.3.0"
        assert result["current_version"] == "1.2.0"

    def test_hotfix_bump(self, db_session):
        release = Release(
            version="1.2.3",
            release_type=ReleaseType.SPRINT,
            status="published",
            created_by="test",
        )
        db_session.add(release)
        db_session.commit()

        result = propose_version(db_session, ReleaseType.HOT_FIX)
        assert result["proposed_version"] == "1.2.4"
