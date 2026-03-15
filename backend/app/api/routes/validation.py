"""Syntax validation API — validate YARA and Sigma rules."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.auth import get_current_user
from app.models.models import User
from app.services.rule_validator import validate_rule, ValidationResult, ValidationIssue

router = APIRouter()


class ValidateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=100_000)


class IssueOut(BaseModel):
    message: str
    field: str | None = None
    line: int | None = None


class ValidateResponse(BaseModel):
    format: str
    valid: bool
    errors: list[IssueOut] = []
    warnings: list[IssueOut] = []


@router.post("/validate", response_model=ValidateResponse)
def validate_rule_endpoint(
    req: ValidateRequest,
    current_user: User = Depends(get_current_user),
):
    result = validate_rule(req.content)
    return ValidateResponse(
        format=result.format,
        valid=result.valid,
        errors=[IssueOut(message=e.message, field=e.field, line=e.line) for e in result.errors],
        warnings=[IssueOut(message=w.message, field=w.field, line=w.line) for w in result.warnings],
    )
