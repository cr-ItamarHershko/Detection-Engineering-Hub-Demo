"""
AI summary generation service.
Generates human-readable summaries from DETERMINISTIC release data only.

The AI never decides release content — it only summarizes system outputs.
Raw structured data is always available alongside any summary.
"""


def generate_release_summary(
    version: str,
    release_type: str,
    status: str,
    rule_count: int,
    added: int = 0,
    modified: int = 0,
    removed: int = 0,
    formats: list[str] | None = None,
    jira_epic_key: str | None = None,
    commit_hash: str | None = None,
    confirmed_by: str | None = None,
) -> str:
    """
    Generate a deterministic, AI-readable summary from release metadata.
    This does NOT use any LLM — it's template-based from structured data.
    """
    type_label = release_type.replace("_", " ").title()
    fmt_str = ", ".join(formats) if formats else "mixed"

    lines = [
        f"## Release Summary: v{version}",
        f"",
        f"**Type:** {type_label}",
        f"**Status:** {status.replace('_', ' ').title()}",
        f"**Total Rules:** {rule_count}",
        f"**Changes:** +{added} added, ~{modified} modified, -{removed} removed",
        f"**Formats:** {fmt_str}",
    ]

    if commit_hash:
        lines.append(f"**Commit:** `{commit_hash}`")
    if confirmed_by:
        lines.append(f"**Published by:** {confirmed_by}")
    if jira_epic_key:
        lines.append(f"**Jira Epic:** {jira_epic_key}")

    lines.append("")

    # Narrative summary
    if status == "published":
        lines.append(
            f"This {type_label.lower()} has been published with {rule_count} detection rules "
            f"({added} new, {modified} updated, {removed} removed) in {fmt_str} format(s). "
            f"The release was manually committed and confirmed by {confirmed_by or 'the user'}."
        )
    elif status == "pending_publish":
        lines.append(
            f"This {type_label.lower()} is prepared with {rule_count} detection rules "
            f"and is awaiting manual commit and publish confirmation from the user."
        )
    else:
        lines.append(
            f"This {type_label.lower()} is in {status} state with {rule_count} detection rules."
        )

    return "\n".join(lines)
