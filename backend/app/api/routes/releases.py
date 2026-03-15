"""
Release management API routes.
Handles release creation, retrieval, commit verification, and Jira integration.

CRITICAL: No route in this module executes git commit or git push.
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.core.database import get_db
from app.core.auth import get_current_user, require_role
from app.models.models import (
    Release, ReleaseItem, ReleaseStatus, ReleaseType, RuleFormat, AuditLog, User, UserRole,
)
from app.schemas.schemas import (
    ReleaseOut, ReleaseOutTAM, ReleaseSummaryOut,
    CommitMessageSuggestion, GitInstructions,
    CommitVerificationRequest, CommitVerificationResult,
)
from app.services.parser import parse_package, detect_format
from app.services.version import propose_version
from app.services.diff import compute_diff
from app.services.commit import generate_commit_message, generate_git_instructions
from app.services.verification import verify_and_confirm
from app.services.jira import create_jira_epic
from app.services.ai_summary import generate_release_summary
from app.services.audit import log_action

router = APIRouter()

# Upload size guard: 10 MB per file, 50 MB total
MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_TOTAL_SIZE = 50 * 1024 * 1024


@router.post("/prepare", response_model=ReleaseOut)
async def prepare_release(
    files: list[UploadFile] = File(...),
    release_type: str = Form(...),
    description: str = Form(""),
    selected_rules: str = Form(""),  # comma-separated rule names, empty = all
    engine_id: int | None = Form(None),
    repository_id: int | None = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.RESEARCHER, UserRole.RELEASE_MANAGER, UserRole.ADMIN)),
):
    """
    Prepare a new release:
    1. Parse uploaded files
    2. Extract rules
    3. Compute diff against previous release
    4. Propose version
    5. Generate commit message and git instructions (text only — NOT executed)
    6. Persist as pending_publish release

    This endpoint does NOT execute git commit or git push.

    Requires: researcher, release_manager, or admin role.
    """
    # created_by is derived from authenticated identity
    created_by = current_user.username

    # Validate release type
    try:
        r_type = ReleaseType(release_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid release type: '{release_type}'. Must be 'sprint' or 'hot_fix'.")

    # Parse all files with size guards
    all_rules: list[dict] = []
    all_formats: set[str] = set()
    parse_errors: list[str] = []
    total_size = 0

    for file in files:
        if not file.filename:
            continue

        content = await file.read()
        file_size = len(content)
        total_size += file_size

        if file_size > MAX_FILE_SIZE:
            parse_errors.append(f"File '{file.filename}' exceeds 10 MB limit ({file_size} bytes).")
            continue
        if total_size > MAX_TOTAL_SIZE:
            raise HTTPException(status_code=413, detail="Total upload size exceeds 50 MB limit.")

        fmt = detect_format(file.filename)
        if fmt is None:
            parse_errors.append(f"Unsupported file type: '{file.filename}'. Use .json, .yar/.yara, or .yml/.yaml.")
            continue

        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            parse_errors.append(f"File '{file.filename}' is not valid UTF-8.")
            continue

        result = parse_package(text, file.filename, fmt)
        if result["validation_errors"]:
            parse_errors.extend(result["validation_errors"])
        all_rules.extend(result["rules"])
        all_formats.add(fmt.value)

    if not all_rules:
        detail = "No valid rules found in uploaded files."
        if parse_errors:
            detail += " Errors: " + "; ".join(parse_errors)
        raise HTTPException(status_code=400, detail=detail)

    # Filter selected rules if specified
    selected = [s.strip() for s in selected_rules.split(",") if s.strip()] if selected_rules else []
    if selected:
        all_rules = [r for r in all_rules if r["rule_name"] in selected]
        if not all_rules:
            raise HTTPException(status_code=400, detail="None of the selected rules were found in the uploaded files.")

    # Compute diff
    diff = compute_diff(db, all_rules, engine_id)
    added = sum(1 for e in diff["entries"] if e["change_type"] == "added")
    modified = sum(1 for e in diff["entries"] if e["change_type"] == "modified")
    removed = sum(1 for e in diff["entries"] if e["change_type"] == "removed")

    # Propose version
    vp = propose_version(db, r_type, engine_id)

    # Generate commit message (text only — user copies this manually)
    commit_msg = generate_commit_message(
        vp["proposed_version"], r_type, len(all_rules), added, modified, removed, description
    )

    # Generate git instructions (text only — user runs these manually)
    git_steps = generate_git_instructions(vp["proposed_version"], r_type, commit_msg)

    # Generate AI summary from deterministic data only
    ai_summary = generate_release_summary(
        version=vp["proposed_version"],
        release_type=r_type.value,
        status=ReleaseStatus.PENDING_PUBLISH.value,
        rule_count=len(all_rules),
        added=added,
        modified=modified,
        removed=removed,
        formats=list(all_formats),
    )

    # Persist release — single transaction
    release = Release(
        version=vp["proposed_version"],
        release_type=r_type,
        status=ReleaseStatus.PENDING_PUBLISH,
        engine_id=engine_id,
        repository_id=repository_id,
        created_by=created_by.strip(),
        description=description,
        package_metadata={
            "parse_errors": parse_errors,
            "formats": list(all_formats),
            "diff": diff,
            "version_proposal": vp,
        },
        suggested_commit_message=commit_msg,
        git_instructions="\n".join(git_steps),
        ai_summary=ai_summary,
    )
    db.add(release)
    db.flush()  # Get release.id without committing

    # Build change_type lookup from diff for O(1) access
    change_lookup = {e["rule_name"]: e["change_type"] for e in diff["entries"]}

    for rule in all_rules:
        fmt_value = RuleFormat.JSON
        if rule.get("file_path"):
            detected = detect_format(rule["file_path"])
            if detected:
                fmt_value = detected

        item = ReleaseItem(
            release_id=release.id,
            rule_name=rule["rule_name"],
            rule_format=fmt_value,
            file_path=rule.get("file_path"),
            content_hash=rule.get("content_hash"),
            change_type=change_lookup.get(rule["rule_name"], "added"),
            selected=True,
            rule_metadata=rule.get("metadata", {}),
        )
        db.add(item)

    # Audit — does not commit independently
    log_action(db, "release_prepared", "release", release.id, created_by.strip(), {
        "version": vp["proposed_version"],
        "release_type": r_type.value,
        "rule_count": len(all_rules),
    })

    # Single commit for the entire prepare operation
    db.commit()
    db.refresh(release)
    return release


@router.get("/{release_id}")
def get_release(release_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    release = db.query(Release).filter(Release.id == release_id).first()
    if not release:
        raise HTTPException(status_code=404, detail="Release not found")
    if current_user.role == UserRole.TAM:
        return ReleaseOutTAM.model_validate(release)
    return ReleaseOut.model_validate(release)


@router.get("/", response_model=list[ReleaseSummaryOut])
def list_releases(
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if limit > 100:
        limit = 100
    releases = (
        db.query(Release)
        .order_by(desc(Release.created_at))
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [
        ReleaseSummaryOut(
            id=r.id,
            version=r.version,
            release_type=r.release_type,
            status=r.status,
            created_by=r.created_by,
            created_at=r.created_at,
            item_count=len(r.items),
            jira_epic_key=r.jira_epic_key,
        )
        for r in releases
    ]


@router.post("/{release_id}/confirm", response_model=CommitVerificationResult)
def confirm_publish(
    release_id: int,
    req: CommitVerificationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.RESEARCHER, UserRole.RELEASE_MANAGER, UserRole.ADMIN)),
):
    """
    Accept a user-provided commit hash and record publish confirmation.
    Jira Epic is created ONLY after successful confirmation.

    This endpoint does NOT execute git commit or git push.

    Requires: researcher, release_manager, or admin role.
    Jira creation: triggered by researcher/release_manager/admin — justified because
    only users who can prepare and confirm releases should trigger Jira Epic creation.
    """
    # confirmed_by is derived from authenticated identity, not from request body
    confirmed_by = current_user.username
    result = verify_and_confirm(db, release_id, req.commit_hash, confirmed_by)
    if not result["verified"]:
        raise HTTPException(status_code=400, detail=result["details"])

    # Jira Epic creation — ONLY after confirmed publish
    release = db.query(Release).filter(Release.id == release_id).first()
    if release:
        jira_result = create_jira_epic(
            version=release.version,
            release_type=release.release_type,
            rule_count=len(release.items),
            commit_hash=req.commit_hash,
            confirmed_by=confirmed_by,
        )
        release.jira_epic_key = jira_result.get("epic_key")
        release.jira_epic_url = jira_result.get("epic_url")
        release.jira_epic_title = jira_result.get("epic_title")

        # Audit Jira creation attempt
        log_action(db, "jira_epic_attempted", "release", release_id, confirmed_by, {
            "success": jira_result.get("success", False),
            "stub": jira_result.get("stub", True),
            "epic_key": jira_result.get("epic_key"),
        })

        # Regenerate AI summary with published state
        release.ai_summary = generate_release_summary(
            version=release.version,
            release_type=release.release_type.value,
            status=ReleaseStatus.PUBLISHED.value,
            rule_count=len(release.items),
            formats=release.package_metadata.get("formats", []),
            jira_epic_key=jira_result.get("epic_key"),
            commit_hash=req.commit_hash,
            confirmed_by=confirmed_by,
        )

    # Single commit for confirmation + Jira + summary update
    db.commit()

    return result


@router.get("/{release_id}/commit-message", response_model=CommitMessageSuggestion)
def get_commit_message(release_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.RESEARCHER, UserRole.RELEASE_MANAGER, UserRole.MANAGER, UserRole.VIEWER, UserRole.ADMIN))):
    release = db.query(Release).filter(Release.id == release_id).first()
    if not release:
        raise HTTPException(status_code=404, detail="Release not found")
    return CommitMessageSuggestion(
        message=release.suggested_commit_message or "",
        release_id=release.id,
        version=release.version,
    )


@router.get("/{release_id}/git-instructions", response_model=GitInstructions)
def get_git_instructions(release_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(UserRole.RESEARCHER, UserRole.RELEASE_MANAGER, UserRole.MANAGER, UserRole.VIEWER, UserRole.ADMIN))):
    """
    Return manual git instructions for the user.
    The platform does NOT execute these commands.
    """
    release = db.query(Release).filter(Release.id == release_id).first()
    if not release:
        raise HTTPException(status_code=404, detail="Release not found")
    return GitInstructions(
        steps=(release.git_instructions or "").split("\n"),
        release_id=release.id,
    )
