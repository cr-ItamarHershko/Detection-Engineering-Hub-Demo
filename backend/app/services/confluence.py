"""Confluence integration — search, list preset pages, fetch page content."""

import base64
import re
from typing import Any

import httpx

from app.core.config import settings

PRESET_CATEGORIES = [
    {"id": "release", "label": "Release Procedures", "cql": 'space in (DET, "Detection Hub") AND label = "release-procedure"'},
    {"id": "jira", "label": "Jira Guides", "cql": 'space in (DET, "Detection Hub") AND label = "jira"'},
    {"id": "fp", "label": "FP Management", "cql": 'space in (DET, "Detection Hub") AND label = "false-positive"'},
    {"id": "training", "label": "Training Materials", "cql": 'space in (DET, "Detection Hub") AND label = "training"'},
    {"id": "sensor", "label": "Sensor Docs", "cql": 'space in (DET, "Detection Hub") AND label = "sensor"'},
    {"id": "infra", "label": "Backend/Infra", "cql": 'space in (DET, "Detection Hub") AND label = "infrastructure"'},
]


def _is_configured() -> bool:
    return bool(settings.CONFLUENCE_BASE_URL and settings.CONFLUENCE_API_TOKEN and settings.CONFLUENCE_USER_EMAIL)


def _auth_headers() -> dict[str, str]:
    creds = f"{settings.CONFLUENCE_USER_EMAIL}:{settings.CONFLUENCE_API_TOKEN}"
    b64 = base64.b64encode(creds.encode()).decode()
    return {"Authorization": f"Basic {b64}"}


def _strip_html(html: str) -> str:
    if not html:
        return ""
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"&amp;", "&", text)
    text = re.sub(r"&lt;", "<", text)
    text = re.sub(r"&gt;", ">", text)
    text = re.sub(r"&quot;", '"', text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def list_preset_pages() -> dict[str, Any]:
    """Return preset category buttons. If not configured, return stub."""
    if not _is_configured():
        return {"configured": False, "categories": PRESET_CATEGORIES, "pages": []}

    try:
        with httpx.Client(timeout=15.0) as client:
            base = settings.CONFLUENCE_BASE_URL.rstrip("/")
            all_pages: list[dict] = []
            for cat in PRESET_CATEGORIES:
                url = f"{base}/rest/api/content/search"
                params = {"cql": cat["cql"], "limit": 5}
                r = client.get(url, params=params, headers=_auth_headers())
                if r.status_code == 200:
                    data = r.json()
                    results = data.get("results", [])
                    for p in results:
                        all_pages.append({
                            "id": p.get("id"),
                            "title": p.get("title", ""),
                            "space": p.get("space", {}).get("key", ""),
                            "category": cat["label"],
                        })
            return {"configured": True, "categories": PRESET_CATEGORIES, "pages": all_pages}
    except Exception:
        return {"configured": False, "categories": PRESET_CATEGORIES, "pages": []}


def search_pages(q: str) -> dict[str, Any]:
    """Search Confluence via CQL. If not configured, return empty."""
    if not _is_configured():
        return {"configured": False, "results": []}

    if not q or not q.strip():
        return {"configured": True, "results": []}

    try:
        with httpx.Client(timeout=15.0) as client:
            base = settings.CONFLUENCE_BASE_URL.rstrip("/")
            safe_q = q.strip().replace('"', '\\"')[:100]
            cql = f'text ~ "{safe_q}"'
            url = f"{base}/rest/api/content/search"
            params = {"cql": cql, "limit": 20}
            r = client.get(url, params=params, headers=_auth_headers())
            if r.status_code != 200:
                return {"configured": True, "results": []}
            data = r.json()
            results = []
            for p in data.get("results", []):
                excerpt = ""
                if "excerpt" in p:
                    excerpt = _strip_html(p["excerpt"])
                results.append({
                    "id": p.get("id"),
                    "title": p.get("title", ""),
                    "space": p.get("space", {}).get("key", ""),
                    "snippet": excerpt,
                })
            return {"configured": True, "results": results}
    except Exception:
        return {"configured": True, "results": []}


def get_page_content(page_id: str) -> dict[str, Any]:
    """Get page content by ID. If not configured, return empty."""
    if not _is_configured():
        return {"configured": False, "title": "", "content": "", "url": ""}

    try:
        with httpx.Client(timeout=15.0) as client:
            base = settings.CONFLUENCE_BASE_URL.rstrip("/")
            url = f"{base}/rest/api/content/{page_id}"
            params = {"expand": "body.storage,version"}
            r = client.get(url, params=params, headers=_auth_headers())
            if r.status_code != 200:
                return {"configured": True, "title": "", "content": "", "url": ""}
            data = r.json()
            body = data.get("body", {}).get("storage", {}).get("value", "")
            title = data.get("title", "")
            web_url = f"{base}/pages/viewpage.action?pageId={page_id}"
            content = _strip_html(body) if body else ""
            return {"configured": True, "title": title, "content": content, "url": web_url}
    except Exception:
        return {"configured": True, "title": "", "content": "", "url": ""}
