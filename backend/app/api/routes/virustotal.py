"""VirusTotal Retrohunt API — submit, list jobs, get matches."""

from fastapi import APIRouter, Depends, Header, Query
from pydantic import BaseModel, Field
from typing import Optional

from app.core.auth import get_current_user, require_role
from app.models.models import User, UserRole
from app.services.virustotal import (
    submit_retrohunt,
    list_retrohunt_jobs,
    get_retrohunt_job,
    get_retrohunt_matches,
)

router = APIRouter()


class SubmitRetrohuntRequest(BaseModel):
    content: str = Field(..., min_length=10, max_length=1_000_000)
    corpus: str = Field("main", pattern="^(main|goodware)$")


def _resolve_key(header_key: Optional[str]) -> Optional[str]:
    """Use per-request key if provided, fall back to env-configured key."""
    return (header_key or "").strip() or None


@router.post("/retrohunt")
def vt_submit_retrohunt(
    req: SubmitRetrohuntRequest,
    x_vt_api_key: Optional[str] = Header(None, alias="X-VT-Api-Key"),
    current_user: User = Depends(require_role(UserRole.RESEARCHER, UserRole.RELEASE_MANAGER, UserRole.ADMIN)),
):
    result = submit_retrohunt(rules=req.content, corpus=req.corpus, api_key_override=_resolve_key(x_vt_api_key))
    return result


@router.get("/retrohunt")
def vt_list_retrohunt(
    x_vt_api_key: Optional[str] = Header(None, alias="X-VT-Api-Key"),
    current_user: User = Depends(require_role(UserRole.RESEARCHER, UserRole.RELEASE_MANAGER, UserRole.ADMIN)),
):
    return list_retrohunt_jobs(api_key_override=_resolve_key(x_vt_api_key))


@router.get("/retrohunt/{job_id}")
def vt_get_retrohunt_job(
    job_id: str,
    x_vt_api_key: Optional[str] = Header(None, alias="X-VT-Api-Key"),
    current_user: User = Depends(require_role(UserRole.RESEARCHER, UserRole.RELEASE_MANAGER, UserRole.ADMIN)),
):
    return get_retrohunt_job(job_id, api_key_override=_resolve_key(x_vt_api_key))


@router.get("/retrohunt/{job_id}/matches")
def vt_get_retrohunt_matches(
    job_id: str,
    tags: str | None = Query(None, description="Comma-separated tags to filter"),
    limit: int = Query(50, ge=1, le=100),
    cursor: str | None = Query(None),
    x_vt_api_key: Optional[str] = Header(None, alias="X-VT-Api-Key"),
    current_user: User = Depends(require_role(UserRole.RESEARCHER, UserRole.RELEASE_MANAGER, UserRole.ADMIN)),
):
    return get_retrohunt_matches(job_id, tags=tags, limit=limit, cursor=cursor, api_key_override=_resolve_key(x_vt_api_key))
