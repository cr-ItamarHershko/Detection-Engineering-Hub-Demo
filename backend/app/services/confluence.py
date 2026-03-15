"""Confluence integration — search, list preset pages, fetch page content.

Supports both Atlassian Cloud (/wiki/rest/api) and Confluence Server (/rest/api).
Auto-detects based on base URL.
"""

import base64
import re
from typing import Any

import httpx

from app.core.config import settings

try:
    from markdownify import markdownify as _md
    _HAS_MARKDOWNIFY = True
except ImportError:
    _HAS_MARKDOWNIFY = False

PRESET_CATEGORIES = [
    {"id": "release",  "label": "Release Procedures", "keywords": ["release", "procedure", "how to release"]},
    {"id": "jira",     "label": "Jira Guides",         "keywords": ["jira", "ticket", "issue"]},
    {"id": "fp",       "label": "FP Management",       "keywords": ["false positive", "fp management", "rulepack"]},
    {"id": "training", "label": "Training Materials",  "keywords": ["training", "onboarding", "learning"]},
    {"id": "sensor",   "label": "Sensor Docs",         "keywords": ["sensor", "endpoint"]},
    {"id": "infra",    "label": "Backend / Infra",     "keywords": ["backend", "infrastructure", "server"]},
]


def _is_configured() -> bool:
    return bool(
        settings.CONFLUENCE_BASE_URL.strip()
        and settings.CONFLUENCE_API_TOKEN.strip()
        and settings.CONFLUENCE_USER_EMAIL.strip()
    )


def _auth_headers() -> dict[str, str]:
    creds = f"{settings.CONFLUENCE_USER_EMAIL}:{settings.CONFLUENCE_API_TOKEN}"
    b64 = base64.b64encode(creds.encode()).decode()
    return {
        "Authorization": f"Basic {b64}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def _api_base() -> str:
    """Return the correct REST API base path.

    Atlassian Cloud URLs contain '.atlassian.net' and use /wiki/rest/api.
    Confluence Server / Data Center uses /rest/api directly.
    """
    base = settings.CONFLUENCE_BASE_URL.rstrip("/")
    if "atlassian.net" in base:
        # Cloud: base is https://org.atlassian.net — API lives at /wiki/rest/api
        return f"{base}/wiki/rest/api"
    # Server / DC: base already includes the context path
    return f"{base}/rest/api"


def _html_to_markdown(html: str) -> str:
    """Convert Confluence Storage Format HTML to clean, readable Markdown."""
    if not html:
        return ""

    # Pre-process: Confluence uses custom tags — normalise them before conversion
    # ac:structured-macro (code blocks, panels, info boxes)
    # Replace <ac:structured-macro ac:name="code"> with a fenced code block marker
    html = re.sub(
        r'<ac:structured-macro[^>]*ac:name="code"[^>]*>.*?<ac:plain-text-body><!\[CDATA\[(.*?)\]\]></ac:plain-text-body>.*?</ac:structured-macro>',
        r'<pre><code>\1</code></pre>',
        html, flags=re.DOTALL | re.IGNORECASE,
    )
    # Remove remaining ac: / ri: tags (Confluence-specific, not renderable)
    html = re.sub(r'<ac:[^>]+>', '', html)
    html = re.sub(r'</ac:[^>]+>', '', html)
    html = re.sub(r'<ri:[^>]+/>', '', html)
    html = re.sub(r'<ri:[^>]+>', '', html)
    html = re.sub(r'</ri:[^>]+>', '', html)

    if _HAS_MARKDOWNIFY:
        md = _md(
            html,
            heading_style="ATX",          # ## style headings
            bullets="-",                   # use - for lists
            strip=["script", "style"],     # drop these tags entirely
            newline_style="backslash",
        )
    else:
        # Fallback: basic regex strip
        md = re.sub(r"<[^>]+>", " ", html)
        for ent, rep in [("&nbsp;", " "), ("&amp;", "&"), ("&lt;", "<"),
                         ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'")]:
            md = md.replace(ent, rep)

    # Clean up: collapse 3+ blank lines into 2, strip leading/trailing whitespace
    md = re.sub(r'\n{3,}', '\n\n', md)
    return md.strip()


def _strip_html(html: str) -> str:
    """Legacy plain-text strip — used only for search snippets."""
    if not html:
        return ""
    text = re.sub(r"<[^>]+>", " ", html)
    for ent, rep in [("&nbsp;", " "), ("&amp;", "&"), ("&lt;", "<"),
                     ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'")]:
        text = text.replace(ent, rep)
    return re.sub(r"\s+", " ", text).strip()


def _do_search(q: str, limit: int = 20) -> dict[str, Any]:
    """Core CQL search — returns raw result dict or raises on failure."""
    api = _api_base()
    safe_q = q.strip().replace('"', '\\"')[:200]

    # Build CQL: search page title AND body text
    cql = f'type = page AND (title ~ "{safe_q}" OR text ~ "{safe_q}") ORDER BY lastModified DESC'

    with httpx.Client(timeout=20.0) as client:
        r = client.get(
            f"{api}/content/search",
            params={"cql": cql, "limit": limit, "expand": "space,excerpt"},
            headers=_auth_headers(),
        )

    if r.status_code == 401:
        raise ValueError("Confluence authentication failed — check your email and API token.")
    if r.status_code == 403:
        raise ValueError("Access denied — your account may not have permission to search this space.")
    if r.status_code == 400:
        detail = r.json().get("message", r.text)[:200] if r.content else r.text
        raise ValueError(f"Bad CQL query: {detail}")
    if r.status_code != 200:
        raise ValueError(f"Confluence API returned HTTP {r.status_code}: {r.text[:200]}")

    return r.json()


def list_preset_pages() -> dict[str, Any]:
    """Return configured status. If configured, verify connectivity."""
    if not _is_configured():
        return {"configured": False, "categories": PRESET_CATEGORIES, "pages": []}

    try:
        # Lightweight ping — search for any page to confirm credentials work
        _do_search("*", limit=1)
        return {"configured": True, "categories": PRESET_CATEGORIES, "pages": []}
    except Exception:
        # Credentials saved but API not reachable yet (e.g. just saved, settings reloading)
        return {"configured": True, "categories": PRESET_CATEGORIES, "pages": []}


def search_pages(q: str) -> dict[str, Any]:
    """Search Confluence via CQL. Returns results or an error message."""
    if not _is_configured():
        return {"configured": False, "results": [], "error": "Confluence not configured."}

    if not q or not q.strip():
        return {"configured": True, "results": []}

    try:
        data = _do_search(q)
        results = []
        for p in data.get("results", []):
            excerpt = _strip_html(p.get("excerpt", ""))
            space_key = p.get("space", {}).get("key", "")
            space_name = p.get("space", {}).get("name", space_key)
            api = _api_base()
            # Build a direct browser URL
            base = settings.CONFLUENCE_BASE_URL.rstrip("/")
            page_id = p.get("id", "")
            if "atlassian.net" in base:
                url = f"{base}/wiki/pages/viewpage.action?pageId={page_id}"
            else:
                url = f"{base}/pages/viewpage.action?pageId={page_id}"
            results.append({
                "id": page_id,
                "title": p.get("title", ""),
                "space": space_name or space_key,
                "snippet": excerpt,
                "url": url,
            })
        return {"configured": True, "results": results}
    except ValueError as e:
        return {"configured": True, "results": [], "error": str(e)}
    except Exception as e:
        return {"configured": True, "results": [], "error": f"Search failed: {e}"}


def get_page_content(page_id: str) -> dict[str, Any]:
    """Get page content by ID."""
    if not _is_configured():
        return {"configured": False, "title": "", "content": "", "url": ""}

    try:
        api = _api_base()
        base = settings.CONFLUENCE_BASE_URL.rstrip("/")

        with httpx.Client(timeout=20.0) as client:
            r = client.get(
                f"{api}/content/{page_id}",
                params={"expand": "body.storage,version,space"},
                headers=_auth_headers(),
            )

        if r.status_code == 401:
            return {"configured": True, "title": "", "content": "",
                    "url": "", "error": "Authentication failed."}
        if r.status_code != 200:
            return {"configured": True, "title": "", "content": "",
                    "url": "", "error": f"HTTP {r.status_code}"}

        data = r.json()
        body = data.get("body", {}).get("storage", {}).get("value", "")
        title = data.get("title", "")
        if "atlassian.net" in base:
            url = f"{base}/wiki/pages/viewpage.action?pageId={page_id}"
        else:
            url = f"{base}/pages/viewpage.action?pageId={page_id}"
        content = _html_to_markdown(body) if body else ""
        return {"configured": True, "title": title, "content": content, "url": url}
    except Exception as e:
        return {"configured": True, "title": "", "content": "", "url": "", "error": str(e)}
