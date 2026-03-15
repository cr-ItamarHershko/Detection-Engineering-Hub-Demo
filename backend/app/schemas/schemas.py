from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.models import ReleaseType, ReleaseStatus, RuleFormat


# --- Engine ---
class EngineOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    supported_formats: list[str] = []

    class Config:
        from_attributes = True


class EngineCreate(BaseModel):
    name: str
    description: Optional[str] = None
    supported_formats: list[str] = []


# --- Repository ---
class RepositoryOut(BaseModel):
    id: int
    name: str
    url: Optional[str] = None
    engine_id: Optional[int] = None
    default_branch: str = "main"

    class Config:
        from_attributes = True


class RepositoryCreate(BaseModel):
    name: str
    url: Optional[str] = None
    engine_id: Optional[int] = None
    default_branch: str = "main"


# --- Release Item ---
class ReleaseItemOut(BaseModel):
    id: int
    rule_name: str
    rule_format: RuleFormat
    file_path: Optional[str] = None
    content_hash: Optional[str] = None
    change_type: Optional[str] = None
    selected: bool = True
    rule_metadata: dict = {}

    class Config:
        from_attributes = True


class ReleaseItemCreate(BaseModel):
    rule_name: str
    rule_format: RuleFormat
    file_path: Optional[str] = None
    content_hash: Optional[str] = None
    change_type: Optional[str] = None
    selected: bool = True
    rule_metadata: dict = {}


# --- Publish Confirmation ---
class PublishConfirmationOut(BaseModel):
    id: int
    release_id: int
    commit_hash: str
    confirmed_by: str
    verified: bool = False
    verification_details: dict = {}
    confirmed_at: datetime

    class Config:
        from_attributes = True


class PublishConfirmationCreate(BaseModel):
    commit_hash: str = Field(..., min_length=7, max_length=64, pattern=r"^[0-9a-fA-F]+$")
    confirmed_by: str = Field(..., min_length=2, max_length=255)


# --- Release ---
class ReleaseOut(BaseModel):
    id: int
    version: str
    release_type: ReleaseType
    status: ReleaseStatus
    engine_id: Optional[int] = None
    repository_id: Optional[int] = None
    created_by: Optional[str] = None
    description: Optional[str] = None
    package_metadata: dict = {}
    suggested_commit_message: Optional[str] = None
    git_instructions: Optional[str] = None
    ai_summary: Optional[str] = None
    jira_epic_key: Optional[str] = None
    jira_epic_url: Optional[str] = None
    jira_epic_title: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: list[ReleaseItemOut] = []
    publish_confirmation: Optional[PublishConfirmationOut] = None

    class Config:
        from_attributes = True


class ReleaseOutTAM(BaseModel):
    """Restricted release view for TAM role — omits git/commit/repo sensitive fields."""
    id: int
    version: str
    release_type: ReleaseType
    status: ReleaseStatus
    created_by: Optional[str] = None
    description: Optional[str] = None
    ai_summary: Optional[str] = None
    jira_epic_key: Optional[str] = None
    jira_epic_title: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: list[ReleaseItemOut] = []

    class Config:
        from_attributes = True


class ReleaseSummaryOut(BaseModel):
    id: int
    version: str
    release_type: ReleaseType
    status: ReleaseStatus
    created_by: Optional[str] = None
    created_at: datetime
    item_count: int = 0
    jira_epic_key: Optional[str] = None

    class Config:
        from_attributes = True


class ReleaseCreateRequest(BaseModel):
    release_type: ReleaseType
    engine_id: Optional[int] = None
    repository_id: Optional[int] = None
    created_by: str = "system"
    description: Optional[str] = None
    selected_rules: Optional[list[str]] = None  # rule names to include


# --- Upload ---
class UploadResult(BaseModel):
    filename: str
    format: RuleFormat
    rules_found: int
    rules: list[dict]
    validation_errors: list[str] = []
    validation_warnings: list[str] = []


class PackageValidationResult(BaseModel):
    valid: bool
    errors: list[str] = []
    warnings: list[str] = []


# --- Diff / Version ---
class DiffEntry(BaseModel):
    rule_name: str
    change_type: str  # added, modified, removed
    details: Optional[str] = None


class DiffResult(BaseModel):
    previous_version: Optional[str] = None
    entries: list[DiffEntry] = []
    summary: str = ""


class VersionProposal(BaseModel):
    current_version: Optional[str] = None
    proposed_version: str
    release_type: ReleaseType
    reasoning: str


# --- Commit ---
class CommitMessageSuggestion(BaseModel):
    message: str
    release_id: int
    version: str


class GitInstructions(BaseModel):
    steps: list[str]
    release_id: int


class CommitVerificationRequest(BaseModel):
    commit_hash: str = Field(..., min_length=7, max_length=64, pattern=r"^[0-9a-fA-F]+$")
    # confirmed_by is now derived from authenticated user identity, not from request body


class CommitVerificationResult(BaseModel):
    verified: bool
    commit_hash: str
    details: dict = {}


# --- Compare ---
class CompareResult(BaseModel):
    release_a: ReleaseSummaryOut
    release_b: ReleaseSummaryOut
    added: list[ReleaseItemOut] = []
    removed: list[ReleaseItemOut] = []
    modified: list[dict] = []
    summary: str = ""


# --- History ---
class HistoryEntry(BaseModel):
    id: int
    version: str
    release_type: ReleaseType
    status: ReleaseStatus
    created_by: Optional[str] = None
    created_at: datetime
    item_count: int = 0
    jira_epic_key: Optional[str] = None

    class Config:
        from_attributes = True


# --- Audit ---
class AuditLogOut(BaseModel):
    id: int
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[int] = None
    actor: Optional[str] = None
    details: dict = {}
    created_at: datetime

    class Config:
        from_attributes = True
