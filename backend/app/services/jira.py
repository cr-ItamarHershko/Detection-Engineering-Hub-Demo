"""
Jira integration service.
Creates Jira Epics ONLY after publish confirmation.

TODO: Replace stub with real Jira API calls using the Jira REST API.
Requires JIRA_BASE_URL, JIRA_API_TOKEN, JIRA_USER_EMAIL in environment.
"""

from app.core.config import settings
from app.models.models import ReleaseType


def build_epic_title(version: str, release_type: ReleaseType) -> str:
    type_label = "Sprint Release" if release_type == ReleaseType.SPRINT else "Hot Fix"
    return f"[Detection] {type_label} v{version}"


# Jira severity is always SEV-3. SEV-1 and SEV-2 must NEVER be used.
JIRA_SEVERITY = "SEV-3"


def build_epic_description(
    version: str,
    release_type: ReleaseType,
    rule_count: int,
    commit_hash: str,
    confirmed_by: str,
) -> str:
    type_label = "Sprint Release" if release_type == ReleaseType.SPRINT else "Hot Fix"
    return (
        f"Detection rule package release.\n\n"
        f"Version: {version}\n"
        f"Type: {type_label}\n"
        f"Severity: {JIRA_SEVERITY}\n"
        f"Rules: {rule_count}\n"
        f"Commit: {commit_hash}\n"
        f"Published by: {confirmed_by}\n"
    )


def create_jira_epic(
    version: str,
    release_type: ReleaseType,
    rule_count: int,
    commit_hash: str,
    confirmed_by: str,
) -> dict:
    """
    Create a Jira Epic for the release.
    Returns epic key and URL.

    TODO: Implement real Jira API call:
      POST {JIRA_BASE_URL}/rest/api/3/issue
      with auth and payload below.
    """
    title = build_epic_title(version, release_type)
    description = build_epic_description(version, release_type, rule_count, commit_hash, confirmed_by)

    if not settings.JIRA_API_TOKEN:
        # Stub mode — return a placeholder
        return {
            "success": False,
            "stub": True,
            "epic_key": None,
            "epic_url": None,
            "epic_title": title,
            "severity": JIRA_SEVERITY,
            "message": "Jira integration not configured. Set JIRA_API_TOKEN in environment.",
        }

    # TODO: Real implementation
    # import httpx
    # response = httpx.post(
    #     f"{settings.JIRA_BASE_URL}/rest/api/3/issue",
    #     auth=(settings.JIRA_USER_EMAIL, settings.JIRA_API_TOKEN),
    #     json={
    #         "fields": {
    #             "project": {"key": settings.JIRA_PROJECT_KEY},
    #             "summary": title,
    #             "description": description,
    #             "issuetype": {"name": "Epic"},
    #             "priority": {"name": JIRA_SEVERITY},  # Always SEV-3, never SEV-1 or SEV-2
    #         }
    #     },
    # )
    # data = response.json()
    # return {
    #     "success": True,
    #     "stub": False,
    #     "epic_key": data["key"],
    #     "epic_url": f"{settings.JIRA_BASE_URL}/browse/{data['key']}",
    #     "epic_title": title,
    #     "severity": JIRA_SEVERITY,
    # }

    return {
        "success": False,
        "stub": True,
        "epic_key": None,
        "epic_url": None,
        "epic_title": title,
        "severity": JIRA_SEVERITY,
        "message": "Jira API call not yet implemented.",
    }
