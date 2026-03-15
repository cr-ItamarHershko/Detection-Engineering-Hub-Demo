"""VirusTotal Retrohunt integration — submit jobs, list jobs, get matches."""

import time
from typing import Any, Optional

import httpx

from app.core.config import settings

VT_BASE = "https://www.virustotal.com/api/v3"


def _is_configured(api_key_override: Optional[str] = None) -> bool:
    return bool(api_key_override or settings.VIRUSTOTAL_API_KEY)


def _headers(api_key_override: Optional[str] = None) -> dict[str, str]:
    key = api_key_override or settings.VIRUSTOTAL_API_KEY
    return {"x-apikey": key, "Content-Type": "application/json"}


def _demo_jobs() -> list[dict[str, Any]]:
    return [
        {
            "id": "demo-job-1",
            "status": "finished",
            "num_matches": 12,
            "creation_date": int(time.time()) - 86400,
            "corpus": "main",
        },
        {
            "id": "demo-job-2",
            "status": "running",
            "num_matches": 0,
            "creation_date": int(time.time()) - 3600,
            "corpus": "goodware",
        },
    ]


def _demo_matches(tags_filter: list[str] | None = None) -> list[dict[str, Any]]:
    all_matches = [
        {
            "sha256": "a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456",
            "file_name": "sample.exe",
            "tags": ["PE", "executable", "windows"],
            "detection_ratio": "45/70",
            "malicious": 45,
            "total": 70,
            "first_submission_date": "2024-01-15T10:30:00Z",
        },
        {
            "sha256": "b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef12345678",
            "file_name": "document.pdf",
            "tags": ["PDF", "document"],
            "detection_ratio": "2/70",
            "malicious": 2,
            "total": 70,
            "first_submission_date": "2024-01-14T08:00:00Z",
        },
    ]
    if tags_filter:
        return [m for m in all_matches if any(t in m["tags"] for t in tags_filter)]
    return all_matches


def submit_retrohunt(rules: str, corpus: str = "main", api_key_override: Optional[str] = None) -> dict[str, Any]:
    if not _is_configured(api_key_override):
        return {"configured": False, "job": _demo_jobs()[0], "message": "Demo mode — enter your VT API key above"}

    try:
        with httpx.Client(timeout=30.0) as client:
            body = {
                "data": {
                    "type": "retrohunt_job",
                    "attributes": {"rules": rules, "corpus": corpus},
                }
            }
            r = client.post(f"{VT_BASE}/intelligence/retrohunt_jobs", json=body, headers=_headers(api_key_override))
            if r.status_code not in (200, 201):
                return {"configured": True, "error": r.text, "job": None}
            data = r.json()
            job_data = data.get("data", {})
            attrs = job_data.get("attributes", {})
            return {
                "configured": True,
                "job": {
                    "id": job_data.get("id"),
                    "status": attrs.get("status", "starting"),
                    "num_matches": attrs.get("num_matches", 0),
                    "creation_date": attrs.get("creation_date"),
                    "corpus": attrs.get("corpus", corpus),
                },
            }
    except Exception as e:
        return {"configured": True, "error": str(e), "job": None}


def list_retrohunt_jobs(api_key_override: Optional[str] = None) -> dict[str, Any]:
    if not _is_configured(api_key_override):
        return {"configured": False, "jobs": _demo_jobs()}

    try:
        with httpx.Client(timeout=15.0) as client:
            r = client.get(f"{VT_BASE}/intelligence/retrohunt_jobs", headers=_headers(api_key_override))
            if r.status_code == 401:
                return {"configured": True, "jobs": [], "error": "Invalid VT API key — authentication failed."}
            if r.status_code == 403:
                return {"configured": True, "jobs": [], "error": "VT API key does not have retrohunt permissions (requires Premium)."}
            if r.status_code != 200:
                return {"configured": True, "jobs": [], "error": f"VT API returned HTTP {r.status_code}: {r.text[:200]}"}
            data = r.json()
            jobs = []
            for item in data.get("data", []):
                attrs = item.get("attributes", {})
                jobs.append({
                    "id": item.get("id"),
                    "status": attrs.get("status", "unknown"),
                    "num_matches": attrs.get("num_matches", 0),
                    "creation_date": attrs.get("creation_date"),
                    "corpus": attrs.get("corpus", "main"),
                    "progress": attrs.get("progress"),
                    "rules_md5": attrs.get("rules_md5"),
                })
            return {"configured": True, "jobs": jobs}
    except Exception as e:
        return {"configured": True, "jobs": [], "error": str(e)}


def get_retrohunt_job(job_id: str, api_key_override: Optional[str] = None) -> dict[str, Any]:
    if not _is_configured(api_key_override):
        demo = _demo_jobs()[0]
        if job_id == demo["id"]:
            return {"configured": False, "job": demo}
        return {"configured": False, "job": {**demo, "id": job_id, "status": "finished"}}

    try:
        with httpx.Client(timeout=15.0) as client:
            r = client.get(f"{VT_BASE}/intelligence/retrohunt_jobs/{job_id}", headers=_headers(api_key_override))
            if r.status_code != 200:
                return {"configured": True, "job": None}
            data = r.json()
            item = data.get("data", {})
            attrs = item.get("attributes", {})
            return {
                "configured": True,
                "job": {
                    "id": item.get("id"),
                    "status": attrs.get("status"),
                    "num_matches": attrs.get("num_matches", 0),
                    "creation_date": attrs.get("creation_date"),
                    "corpus": attrs.get("corpus"),
                    "progress": attrs.get("progress"),
                },
            }
    except Exception:
        return {"configured": True, "job": None}


def get_retrohunt_matches(
    job_id: str,
    tags: str | None = None,
    limit: int = 50,
    cursor: str | None = None,
    api_key_override: Optional[str] = None,
) -> dict[str, Any]:
    tags_filter = [t.strip() for t in (tags or "").split(",") if t.strip()] if tags else None

    if not _is_configured(api_key_override):
        return {
            "configured": False,
            "matches": _demo_matches(tags_filter),
            "cursor": None,
        }

    try:
        with httpx.Client(timeout=30.0) as client:
            params: dict = {"limit": limit}
            if cursor:
                params["cursor"] = cursor
            r = client.get(
                f"{VT_BASE}/intelligence/retrohunt_jobs/{job_id}/matching_files",
                params=params,
                headers=_headers(api_key_override),
            )
            if r.status_code != 200:
                return {"configured": True, "matches": [], "cursor": None}
            data = r.json()
            matches = []
            for item in data.get("data", []):
                attrs = item.get("attributes", {})
                file_tags = attrs.get("tags", [])
                if tags_filter and not any(t in file_tags for t in tags_filter):
                    continue
                stats = attrs.get("last_analysis_stats", {})
                mal = stats.get("malicious", 0)
                total = sum(stats.values()) or 1
                matches.append({
                    "sha256": attrs.get("sha256", item.get("id", "")),
                    "file_name": attrs.get("meaningful_name") or attrs.get("type_description") or "unknown",
                    "tags": file_tags,
                    "detection_ratio": f"{mal}/{total}",
                    "malicious": mal,
                    "total": total,
                    "first_submission_date": attrs.get("first_submission_date", ""),
                })
            meta = data.get("meta", {})
            return {
                "configured": True,
                "matches": matches,
                "cursor": meta.get("cursor"),
            }
    except Exception:
        return {"configured": True, "matches": [], "cursor": None}
