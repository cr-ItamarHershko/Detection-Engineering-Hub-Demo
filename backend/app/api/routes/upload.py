"""
Upload and parse detection rule packages.
Supports JSON, YARA, and Sigma formats.

This module only parses files in memory — no git operations.
"""

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException

from app.core.auth import get_current_user
from app.models.models import User
from app.services.parser import parse_package, detect_format

router = APIRouter()

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB per file


@router.post("/parse", response_model=None)
async def parse_uploaded_file(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    """Parse an uploaded package file and extract rules."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided.")

    fmt = detect_format(file.filename)
    if fmt is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: '{file.filename}'. Use .json, .yar/.yara, or .yml/.yaml.",
        )

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail=f"File exceeds 10 MB limit ({len(content)} bytes).")

    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 encoded text.")

    result = parse_package(text, file.filename, fmt)
    return result


@router.post("/parse-multiple", response_model=None)
async def parse_multiple_files(files: list[UploadFile] = File(...), current_user: User = Depends(get_current_user)):
    """Parse multiple uploaded files and return combined results."""
    if not files:
        raise HTTPException(status_code=400, detail="No files provided.")

    results = []
    total_size = 0

    for file in files:
        if not file.filename:
            continue

        content = await file.read()
        total_size += len(content)

        if len(content) > MAX_FILE_SIZE:
            results.append({
                "filename": file.filename,
                "format": None,
                "rules_found": 0,
                "rules": [],
                "validation_errors": [f"File exceeds 10 MB limit ({len(content)} bytes)."],
                "validation_warnings": [],
            })
            continue

        if total_size > 50 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="Total upload size exceeds 50 MB limit.")

        fmt = detect_format(file.filename)
        if fmt is None:
            results.append({
                "filename": file.filename,
                "format": None,
                "rules_found": 0,
                "rules": [],
                "validation_errors": [f"Unsupported file type: '{file.filename}'."],
                "validation_warnings": [],
            })
            continue

        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            results.append({
                "filename": file.filename,
                "format": None,
                "rules_found": 0,
                "rules": [],
                "validation_errors": ["File must be UTF-8 encoded text."],
                "validation_warnings": [],
            })
            continue

        results.append(parse_package(text, file.filename, fmt))

    return {"files": results, "total_rules": sum(r["rules_found"] for r in results)}
