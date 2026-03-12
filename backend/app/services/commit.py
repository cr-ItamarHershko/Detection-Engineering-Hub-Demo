"""
Commit message generation and git instruction service.

CRITICAL: This service NEVER executes git commands.
It only generates text for the human user to copy and run manually.
"""

from app.models.models import ReleaseType


def generate_commit_message(
    version: str,
    release_type: ReleaseType,
    rule_count: int,
    added: int = 0,
    modified: int = 0,
    removed: int = 0,
    description: str | None = None,
) -> str:
    """Generate a suggested commit message. The user copies and uses this manually."""
    type_label = "Sprint Release" if release_type == ReleaseType.SPRINT else "Hot Fix"
    lines = [f"release: {type_label} v{version}"]
    lines.append("")
    lines.append(f"Rules: {rule_count} total (+{added} added, ~{modified} modified, -{removed} removed)")
    if description:
        lines.append(f"Description: {description}")
    lines.append(f"Type: {type_label}")
    return "\n".join(lines)


def generate_git_instructions(
    version: str,
    release_type: ReleaseType,
    commit_message: str,
    repository_name: str | None = None,
    branch: str = "main",
) -> list[str]:
    """
    Generate step-by-step manual git instructions for the user.
    The platform NEVER runs these commands — the user does.
    """
    repo_note = f" (repository: {repository_name})" if repository_name else ""
    type_label = "Sprint Release" if release_type == ReleaseType.SPRINT else "Hot Fix"

    steps = [
        f"# Manual publish instructions for {type_label} v{version}{repo_note}",
        f"# 1. Ensure you are on the correct branch",
        f"git checkout {branch}",
        f"git pull origin {branch}",
        "",
        f"# 2. Stage your detection rule files",
        f"git add .",
        "",
        f"# 3. Commit with the suggested message",
        f'git commit -m "{commit_message.splitlines()[0]}"',
        "",
        f"# 4. Push to remote",
        f"git push origin {branch}",
        "",
        f"# 5. Copy the commit hash and paste it back into the Detection Hub",
        f"git rev-parse HEAD",
        "",
        f"# IMPORTANT: The Detection Hub does NOT commit or push on your behalf.",
        f"# You must run these commands yourself.",
    ]
    return steps
