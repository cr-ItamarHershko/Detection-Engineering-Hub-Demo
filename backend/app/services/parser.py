"""
Package parser service.
Handles JSON, YARA, and Sigma file parsing and rule extraction.
"""

import hashlib
import json
from typing import Any

import yaml

from app.models.models import RuleFormat


def parse_json_package(content: str, filename: str) -> dict:
    """Parse a JSON detection package and extract rules."""
    errors: list[str] = []
    warnings: list[str] = []
    rules: list[dict] = []

    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        return {
            "filename": filename,
            "format": RuleFormat.JSON,
            "rules_found": 0,
            "rules": [],
            "validation_errors": [f"Invalid JSON: {e}"],
            "validation_warnings": [],
        }

    # Support both a list of rules or an object with a "rules" key
    rule_list: list[Any] = []
    if isinstance(data, list):
        rule_list = data
    elif isinstance(data, dict):
        if "rules" in data:
            rule_list = data["rules"] if isinstance(data["rules"], list) else []
        else:
            # Treat the whole object as a single rule
            rule_list = [data]
    else:
        errors.append("JSON root must be an object or array")

    for i, rule in enumerate(rule_list):
        if not isinstance(rule, dict):
            warnings.append(f"Rule at index {i} is not an object, skipping")
            continue
        name = rule.get("name") or rule.get("id") or rule.get("title") or f"rule_{i}"
        content_hash = hashlib.sha256(json.dumps(rule, sort_keys=True).encode()).hexdigest()[:16]
        rules.append({
            "rule_name": str(name),
            "file_path": filename,
            "content_hash": content_hash,
            "metadata": rule,
        })

    return {
        "filename": filename,
        "format": RuleFormat.JSON,
        "rules_found": len(rules),
        "rules": rules,
        "validation_errors": errors,
        "validation_warnings": warnings,
    }


def parse_yara_package(content: str, filename: str) -> dict:
    """Parse a YARA file and extract rules."""
    errors: list[str] = []
    warnings: list[str] = []
    rules: list[dict] = []

    try:
        import plyara
        import plyara.exceptions
        parser = plyara.Plyara()
        parsed_rules = parser.parse_string(content)

        for rule in parsed_rules:
            name = rule.get("rule_name", "unknown")
            content_hash = hashlib.sha256(str(rule).encode()).hexdigest()[:16]
            rules.append({
                "rule_name": name,
                "file_path": filename,
                "content_hash": content_hash,
                "metadata": {
                    "tags": rule.get("tags", []),
                    "meta": rule.get("metadata", {}),
                    "strings_count": len(rule.get("strings", [])),
                },
            })
    except ImportError:
        errors.append("plyara not installed — YARA parsing unavailable")
    except (plyara.exceptions.ParseTypeError, plyara.exceptions.ParseValueError) as e:
        errors.append(f"YARA syntax error: {e}")
    except Exception as e:
        errors.append(f"YARA parse error: {type(e).__name__}: {e}")

    return {
        "filename": filename,
        "format": RuleFormat.YARA,
        "rules_found": len(rules),
        "rules": rules,
        "validation_errors": errors,
        "validation_warnings": warnings,
    }


def parse_sigma_package(content: str, filename: str) -> dict:
    """Parse a Sigma YAML file and extract rules."""
    errors: list[str] = []
    warnings: list[str] = []
    rules: list[dict] = []

    try:
        docs = list(yaml.safe_load_all(content))
        for i, doc in enumerate(docs):
            if not isinstance(doc, dict):
                warnings.append(f"Sigma document {i} is not a mapping, skipping")
                continue
            name = doc.get("title") or doc.get("id") or f"sigma_rule_{i}"
            content_hash = hashlib.sha256(
                yaml.dump(doc, sort_keys=True).encode()
            ).hexdigest()[:16]
            rules.append({
                "rule_name": str(name),
                "file_path": filename,
                "content_hash": content_hash,
                "metadata": {
                    "status": doc.get("status"),
                    "level": doc.get("level"),
                    "logsource": doc.get("logsource"),
                    "author": doc.get("author"),
                    "description": doc.get("description"),
                },
            })
    except yaml.YAMLError as e:
        errors.append(f"YAML parse error: {e}")

    return {
        "filename": filename,
        "format": RuleFormat.SIGMA,
        "rules_found": len(rules),
        "rules": rules,
        "validation_errors": errors,
        "validation_warnings": warnings,
    }


def detect_format(filename: str) -> RuleFormat | None:
    """Detect rule format from filename extension."""
    lower = filename.lower()
    if lower.endswith(".json"):
        return RuleFormat.JSON
    elif lower.endswith((".yar", ".yara")):
        return RuleFormat.YARA
    elif lower.endswith((".yml", ".yaml")):
        return RuleFormat.SIGMA
    return None


def parse_package(content: str, filename: str, fmt: RuleFormat | None = None) -> dict:
    """Parse a package file, auto-detecting format if not specified."""
    if fmt is None:
        fmt = detect_format(filename)
    if fmt is None:
        return {
            "filename": filename,
            "format": None,
            "rules_found": 0,
            "rules": [],
            "validation_errors": [f"Cannot detect format for '{filename}'. Use .json, .yar/.yara, or .yml/.yaml"],
            "validation_warnings": [],
        }
    if fmt == RuleFormat.JSON:
        return parse_json_package(content, filename)
    elif fmt == RuleFormat.YARA:
        return parse_yara_package(content, filename)
    elif fmt == RuleFormat.SIGMA:
        return parse_sigma_package(content, filename)
    return {
        "filename": filename,
        "format": fmt,
        "rules_found": 0,
        "rules": [],
        "validation_errors": [f"Unsupported format: {fmt}"],
        "validation_warnings": [],
    }
