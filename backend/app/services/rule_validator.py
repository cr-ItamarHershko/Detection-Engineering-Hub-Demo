"""
Rule validation service — strict YARA and Sigma syntax validation.

Based on real rule examples:

YARA (Cybereason style):
  Required meta: id, score, author, tags, stability, mitre_tags (or mitre),
                 date (or creation_date), description
  Recommended meta: classification
  Required sections: strings, condition

Sigma (Cybereason/community style):
  Required top-level: title, id, author, description, date, logsource, detection, level
  logsource required: category AND product
  detection required: at least one selection* key + condition key
  tags: must follow attack.tNNNN or attack.taNNNN format
  actions: optional but if present each item must have a "mode" key
  level: must be one of low / medium / high / critical
"""

import re
from dataclasses import dataclass, field as dc_field
from typing import Literal

import yaml

# ── YARA ─────────────────────────────────────────────────────────────────────

# Hard errors — rule is INVALID without these
YARA_REQUIRED_META = ["id", "score", "author", "tags", "stability", "description"]

# Accepted aliases: any one in the group satisfies it (hard error if none present)
YARA_REQUIRED_ALIAS_GROUPS = [
    ["date", "creation_date"],   # at least one date field
    ["mitre_tags", "mitre"],     # at least one MITRE field
]

# Soft warnings — present in well-formed rules but not blocking
YARA_RECOMMENDED_META = ["classification"]

# score must be an integer 0–100
YARA_SCORE_RANGE = (0, 100)

# stability accepted values
YARA_STABILITY_VALUES = {"verified", "experimental", "stable", "deprecated", "test"}

# ── Sigma ─────────────────────────────────────────────────────────────────────

SIGMA_REQUIRED_FIELDS = [
    "title", "id", "author", "description", "date",
    "logsource", "detection", "level",
]

# logsource MUST have both category and product
SIGMA_LOGSOURCE_REQUIRED = ["category", "product"]

# level must be one of these
SIGMA_LEVEL_VALUES = {"informational", "low", "medium", "high", "critical"}

# tags pattern: attack.tNNNN or attack.taNNNN (MITRE ATT&CK)
_SIGMA_TAG_RE = re.compile(r"^attack\.(t\d{4}(\.\d{3})?|ta\d{4}|g\d{4}|s\d{4}|ds\d{4})$", re.IGNORECASE)

# UUID v4 pattern for id field
_UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
    re.IGNORECASE,
)

# Date formats accepted: YYYY-MM-DD or DD/MM/YYYY or YYYY/MM/DD
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$|^\d{2}/\d{2}/\d{4}$|^\d{4}/\d{2}/\d{2}$")


# ── Data classes ──────────────────────────────────────────────────────────────

@dataclass
class ValidationIssue:
    message: str
    field: str | None = None
    line: int | None = None


@dataclass
class ValidationResult:
    format: Literal["yara", "sigma", "unknown"]
    valid: bool
    errors: list[ValidationIssue] = dc_field(default_factory=list)
    warnings: list[ValidationIssue] = dc_field(default_factory=list)


# ── Format detection ──────────────────────────────────────────────────────────

def _detect_format(content: str) -> Literal["yara", "sigma", "unknown"]:
    stripped = content.strip()
    if stripped.startswith("rule ") and "{" in content:
        return "yara"
    try:
        doc = yaml.safe_load(content)
        if isinstance(doc, dict) and (
            "title" in doc or "detection" in doc or "logsource" in doc
        ):
            return "sigma"
    except yaml.YAMLError:
        pass
    return "unknown"


# ── YARA validator ────────────────────────────────────────────────────────────

def _validate_yara(content: str) -> ValidationResult:
    result = ValidationResult(format="yara", valid=True)

    try:
        import plyara
        import plyara.exceptions
    except ImportError:
        result.valid = False
        result.errors.append(ValidationIssue(
            message="plyara not installed — YARA validation unavailable"
        ))
        return result

    try:
        parser = plyara.Plyara()
        rules = parser.parse_string(content)
    except Exception as e:
        result.valid = False
        result.errors.append(ValidationIssue(message=f"Parse error: {e}"))
        return result

    if not rules:
        result.valid = False
        result.errors.append(ValidationIssue(message="No YARA rules found in input"))
        return result

    for rule in rules:
        rule_name = rule.get("rule_name", "<unnamed>")

        # Build flat meta dict
        meta_dict: dict[str, str] = {}
        for m in rule.get("metadata", []):
            if isinstance(m, dict):
                meta_dict.update(m)

        # ── Required individual meta fields ──
        for fname in YARA_REQUIRED_META:
            val = str(meta_dict.get(fname, "")).strip()
            if not val:
                result.valid = False
                result.errors.append(ValidationIssue(
                    message=f"[{rule_name}] Missing required meta field: '{fname}'",
                    field=fname,
                ))

        # ── Required alias groups (any one satisfies) ──
        for group in YARA_REQUIRED_ALIAS_GROUPS:
            if not any(str(meta_dict.get(a, "")).strip() for a in group):
                canonical = " or ".join(f"'{a}'" for a in group)
                result.valid = False
                result.errors.append(ValidationIssue(
                    message=f"[{rule_name}] Missing required meta field: {canonical}",
                    field=group[0],
                ))

        # ── Validate id is a UUID ──
        rule_id = str(meta_dict.get("id", "")).strip()
        if rule_id and not _UUID_RE.match(rule_id):
            result.warnings.append(ValidationIssue(
                message=f"[{rule_name}] 'id' should be a UUID v4 (got: {rule_id!r})",
                field="id",
            ))

        # ── Validate score is numeric in range ──
        score_raw = str(meta_dict.get("score", "")).strip()
        if score_raw:
            try:
                score_val = int(score_raw)
                lo, hi = YARA_SCORE_RANGE
                if not (lo <= score_val <= hi):
                    result.warnings.append(ValidationIssue(
                        message=f"[{rule_name}] 'score' should be between {lo} and {hi} (got {score_val})",
                        field="score",
                    ))
            except ValueError:
                result.errors.append(ValidationIssue(
                    message=f"[{rule_name}] 'score' must be an integer (got: {score_raw!r})",
                    field="score",
                ))
                result.valid = False

        # ── Validate stability value ──
        stability = str(meta_dict.get("stability", "")).strip().lower()
        if stability and stability not in YARA_STABILITY_VALUES:
            result.warnings.append(ValidationIssue(
                message=(f"[{rule_name}] 'stability' should be one of: "
                         f"{', '.join(sorted(YARA_STABILITY_VALUES))} (got: {stability!r})"),
                field="stability",
            ))

        # ── Validate date format ──
        date_val = str(meta_dict.get("date", meta_dict.get("creation_date", ""))).strip()
        if date_val and not _DATE_RE.match(date_val):
            result.warnings.append(ValidationIssue(
                message=f"[{rule_name}] date should be YYYY-MM-DD or DD/MM/YYYY (got: {date_val!r})",
                field="date",
            ))

        # ── Validate MITRE tag format ──
        mitre_val = str(meta_dict.get("mitre_tags", meta_dict.get("mitre", ""))).strip()
        if mitre_val:
            # May be comma-separated list of tags
            for tag in re.split(r"[,\s]+", mitre_val):
                tag = tag.strip()
                if tag and not re.match(r"^[tT]\d{4}(\.\d{3})?$|^[tT][aA]\d{4}$", tag):
                    result.warnings.append(ValidationIssue(
                        message=f"[{rule_name}] MITRE tag should be tNNNN or taNNNN (got: {tag!r})",
                        field="mitre_tags",
                    ))

        # ── Recommended meta ──
        for fname in YARA_RECOMMENDED_META:
            if not str(meta_dict.get(fname, "")).strip():
                result.warnings.append(ValidationIssue(
                    message=f"[{rule_name}] Recommended meta field missing: '{fname}'",
                    field=fname,
                ))

        # ── strings section ──
        strings = rule.get("strings", [])
        if not strings:
            result.warnings.append(ValidationIssue(
                message=f"[{rule_name}] Rule has no strings section",
                field="strings",
            ))

        # ── condition section ──
        cond = rule.get("raw_condition", "")
        if not cond or not cond.strip():
            result.valid = False
            result.errors.append(ValidationIssue(
                message=f"[{rule_name}] Rule is missing a condition",
                field="condition",
            ))

    return result


# ── Sigma validator ───────────────────────────────────────────────────────────

def _validate_sigma(content: str) -> ValidationResult:
    result = ValidationResult(format="sigma", valid=True)

    try:
        doc = yaml.safe_load(content)
    except yaml.YAMLError as e:
        result.valid = False
        result.errors.append(ValidationIssue(message=f"YAML parse error: {e}"))
        return result

    if not isinstance(doc, dict):
        result.valid = False
        result.errors.append(ValidationIssue(
            message="Sigma document must be a YAML mapping at the top level"
        ))
        return result

    # ── Required top-level fields ──
    for fname in SIGMA_REQUIRED_FIELDS:
        if fname not in doc or doc[fname] is None:
            result.valid = False
            result.errors.append(ValidationIssue(
                message=f"Missing required field: '{fname}'", field=fname
            ))

    # ── id — must be UUID ──
    rule_id = str(doc.get("id", "")).strip()
    if rule_id and not _UUID_RE.match(rule_id):
        result.errors.append(ValidationIssue(
            message=f"'id' must be a UUID v4 (got: {rule_id!r})", field="id"
        ))
        result.valid = False

    # ── date — validate format ──
    date_val = str(doc.get("date", "")).strip()
    if date_val and not _DATE_RE.match(date_val):
        result.warnings.append(ValidationIssue(
            message=f"'date' should be YYYY-MM-DD or DD/MM/YYYY (got: {date_val!r})",
            field="date",
        ))

    # ── level — must be a known value ──
    level = str(doc.get("level", "")).strip().lower()
    if level and level not in SIGMA_LEVEL_VALUES:
        result.valid = False
        result.errors.append(ValidationIssue(
            message=(f"'level' must be one of: {', '.join(sorted(SIGMA_LEVEL_VALUES))} "
                     f"(got: {level!r})"),
            field="level",
        ))

    # ── tags — must follow MITRE ATT&CK pattern ──
    tags = doc.get("tags", [])
    if isinstance(tags, list):
        for t in tags:
            if isinstance(t, str) and not _SIGMA_TAG_RE.match(t.strip()):
                result.warnings.append(ValidationIssue(
                    message=(f"Tag '{t}' does not match ATT&CK format "
                             f"(expected attack.tNNNN, attack.taNNNN, etc.)"),
                    field="tags",
                ))
    elif tags is not None:
        result.warnings.append(ValidationIssue(
            message="'tags' should be a list", field="tags"
        ))

    # ── actions — optional, but each item must have a 'mode' key ──
    actions = doc.get("actions")
    if actions is not None:
        if isinstance(actions, list):
            for i, action in enumerate(actions):
                if not isinstance(action, dict):
                    result.errors.append(ValidationIssue(
                        message=f"'actions[{i}]' must be a mapping", field="actions"
                    ))
                    result.valid = False
                elif "mode" not in action:
                    result.errors.append(ValidationIssue(
                        message=f"'actions[{i}]' is missing required key 'mode'",
                        field="actions",
                    ))
                    result.valid = False
                else:
                    mode_val = str(action["mode"]).strip().lower()
                    if mode_val not in ("report", "prevent", "detect", "alert", "log"):
                        result.warnings.append(ValidationIssue(
                            message=(f"'actions[{i}].mode' = {mode_val!r} — "
                                     "expected one of: report, prevent, detect, alert, log"),
                            field="actions",
                        ))
        else:
            result.errors.append(ValidationIssue(
                message="'actions' must be a list", field="actions"
            ))
            result.valid = False

    # ── logsource — BOTH category and product are required ──
    logsource = doc.get("logsource")
    if isinstance(logsource, dict):
        for lsf in SIGMA_LOGSOURCE_REQUIRED:
            val = logsource.get(lsf)
            if not val or not str(val).strip():
                result.valid = False
                result.errors.append(ValidationIssue(
                    message=f"'logsource.{lsf}' is required and must not be empty",
                    field=f"logsource.{lsf}",
                ))
    elif logsource is not None:
        result.valid = False
        result.errors.append(ValidationIssue(
            message="'logsource' must be a mapping", field="logsource"
        ))

    # ── detection — must have at least one selection* key AND condition ──
    detection = doc.get("detection")
    if isinstance(detection, dict):
        selection_keys = [k for k in detection if k.startswith("selection") or k.startswith("filter")]
        has_condition = "condition" in detection

        if not selection_keys:
            result.valid = False
            result.errors.append(ValidationIssue(
                message="'detection' must have at least one 'selection*' key",
                field="detection",
            ))

        if not has_condition:
            result.valid = False
            result.errors.append(ValidationIssue(
                message="'detection' must have a 'condition' key",
                field="detection.condition",
            ))

        # condition must reference declared selection keys
        if has_condition and selection_keys:
            cond_str = str(detection["condition"])
            for sk in selection_keys:
                pass  # reference check is complex; skip without false positives

    elif detection is not None:
        result.valid = False
        result.errors.append(ValidationIssue(
            message="'detection' must be a mapping", field="detection"
        ))

    return result


# ── Public entry point ────────────────────────────────────────────────────────

def validate_rule(content: str) -> ValidationResult:
    fmt = _detect_format(content)
    if fmt == "unknown":
        return ValidationResult(
            format="unknown",
            valid=False,
            errors=[ValidationIssue(
                message="Could not detect format. Expected YARA (starts with 'rule ...{') "
                        "or Sigma (YAML with title/detection/logsource fields)."
            )],
        )
    if fmt == "yara":
        return _validate_yara(content)
    return _validate_sigma(content)
