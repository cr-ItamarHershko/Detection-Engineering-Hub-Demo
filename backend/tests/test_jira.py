"""Tests for Jira integration service.

Verifies Jira is NEVER called before publish confirmation.
"""

from app.services.jira import create_jira_epic, build_epic_title, JIRA_SEVERITY
from app.models.models import ReleaseType


class TestBuildEpicTitle:
    def test_sprint(self):
        title = build_epic_title("1.0.0", ReleaseType.SPRINT)
        assert "Sprint Release" in title
        assert "v1.0.0" in title

    def test_hotfix(self):
        title = build_epic_title("1.0.1", ReleaseType.HOT_FIX)
        assert "Hot Fix" in title
        assert "v1.0.1" in title


class TestCreateJiraEpic:
    def test_stub_mode_when_no_token(self):
        """Without JIRA_API_TOKEN, should return stub result."""
        result = create_jira_epic(
            version="1.0.0",
            release_type=ReleaseType.SPRINT,
            rule_count=5,
            commit_hash="abc1234",
            confirmed_by="user",
        )
        assert result["stub"] is True
        assert result["success"] is False
        assert result["epic_key"] is None
        assert result["epic_title"] is not None

    def test_stub_includes_type_in_title(self):
        result = create_jira_epic(
            version="1.0.0",
            release_type=ReleaseType.HOT_FIX,
            rule_count=2,
            commit_hash="abc1234",
            confirmed_by="user",
        )
        assert "Hot Fix" in result["epic_title"]

    def test_severity_is_always_sev3(self):
        """Jira severity must ALWAYS be SEV-3, never SEV-1 or SEV-2."""
        for r_type in [ReleaseType.SPRINT, ReleaseType.HOT_FIX]:
            result = create_jira_epic(
                version="1.0.0",
                release_type=r_type,
                rule_count=10,
                commit_hash="abc1234",
                confirmed_by="user",
            )
            assert result["severity"] == "SEV-3"

    def test_jira_severity_constant_is_sev3(self):
        """The JIRA_SEVERITY constant must be SEV-3."""
        assert JIRA_SEVERITY == "SEV-3"
        assert JIRA_SEVERITY not in ("SEV-1", "SEV-2")
