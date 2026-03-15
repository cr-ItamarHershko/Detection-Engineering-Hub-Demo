"""Confluence API — list preset pages, search, get page content, save credentials."""

import os
import re
from pathlib import Path

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.core.auth import get_current_user, require_role
from app.models.models import User, UserRole
from app.services.confluence import list_preset_pages, search_pages, get_page_content

router = APIRouter()

# .env lives one level above the 'app' package, inside the backend directory
_ENV_PATH = Path(__file__).resolve().parents[3] / ".env"


class ConfluenceCredentials(BaseModel):
    base_url: str = ""
    api_token: str = ""
    user_email: str = ""


def _update_env(key: str, value: str) -> None:
    """Write or update a KEY=value line in the .env file."""
    env_path = _ENV_PATH
    content = env_path.read_text() if env_path.exists() else ""
    lines = content.splitlines()
    pattern = re.compile(rf"^{re.escape(key)}\s*=.*$")
    new_line = f'{key}="{value}"'
    replaced = False
    new_lines = []
    for line in lines:
        if pattern.match(line):
            new_lines.append(new_line)
            replaced = True
        else:
            new_lines.append(line)
    if not replaced:
        new_lines.append(new_line)
    env_path.write_text("\n".join(new_lines) + "\n")


@router.get("/pages")
def confluence_list_pages(current_user: User = Depends(get_current_user)):
    return list_preset_pages()


@router.get("/search")
def confluence_search(
    q: str = Query("", max_length=200),
    current_user: User = Depends(get_current_user),
):
    return search_pages(q)


@router.get("/page/{page_id}")
def confluence_get_page(
    page_id: str,
    current_user: User = Depends(get_current_user),
):
    return get_page_content(page_id)


@router.post("/credentials")
def save_confluence_credentials(
    creds: ConfluenceCredentials,
    current_user: User = Depends(require_role(
        UserRole.ADMIN, UserRole.MANAGER, UserRole.RELEASE_MANAGER, UserRole.RESEARCHER
    )),
):
    """Persist Confluence credentials to the backend .env file."""
    if creds.base_url:
        _update_env("CONFLUENCE_BASE_URL", creds.base_url.rstrip("/"))
    if creds.api_token:
        _update_env("CONFLUENCE_API_TOKEN", creds.api_token)
    if creds.user_email:
        _update_env("CONFLUENCE_USER_EMAIL", creds.user_email)

    # Reload settings in-process so the service picks them up immediately
    from app.core.config import settings
    if creds.base_url:
        settings.CONFLUENCE_BASE_URL = creds.base_url.rstrip("/")
    if creds.api_token:
        settings.CONFLUENCE_API_TOKEN = creds.api_token
    if creds.user_email:
        settings.CONFLUENCE_USER_EMAIL = creds.user_email

    return {"saved": True, "env_path": str(_ENV_PATH)}
