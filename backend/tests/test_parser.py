"""Tests for parser service."""

from app.services.parser import parse_package, detect_format, parse_json_package
from app.models.models import RuleFormat


class TestDetectFormat:
    def test_json(self):
        assert detect_format("rules.json") == RuleFormat.JSON

    def test_yara(self):
        assert detect_format("rules.yar") == RuleFormat.YARA
        assert detect_format("rules.yara") == RuleFormat.YARA

    def test_sigma(self):
        assert detect_format("rules.yml") == RuleFormat.SIGMA
        assert detect_format("rules.yaml") == RuleFormat.SIGMA

    def test_unknown(self):
        assert detect_format("rules.txt") is None
        assert detect_format("rules.exe") is None

    def test_case_insensitive(self):
        assert detect_format("RULES.JSON") == RuleFormat.JSON
        assert detect_format("Rules.YAR") == RuleFormat.YARA


class TestParseJsonPackage:
    def test_array_of_rules(self):
        content = '[{"name": "rule1"}, {"name": "rule2"}]'
        result = parse_package(content, "test.json")
        assert result["rules_found"] == 2
        assert result["validation_errors"] == []
        assert result["rules"][0]["rule_name"] == "rule1"
        assert result["rules"][1]["rule_name"] == "rule2"

    def test_object_with_rules_key(self):
        content = '{"rules": [{"name": "r1"}]}'
        result = parse_package(content, "test.json")
        assert result["rules_found"] == 1

    def test_single_object(self):
        content = '{"name": "single_rule", "severity": "high"}'
        result = parse_package(content, "test.json")
        assert result["rules_found"] == 1
        assert result["rules"][0]["rule_name"] == "single_rule"

    def test_invalid_json(self):
        result = parse_package("{invalid", "test.json")
        assert result["rules_found"] == 0
        assert len(result["validation_errors"]) > 0
        assert "Invalid JSON" in result["validation_errors"][0]

    def test_empty_array(self):
        result = parse_package("[]", "test.json")
        assert result["rules_found"] == 0
        assert result["validation_errors"] == []

    def test_non_object_items(self):
        result = parse_package('[1, 2, "three"]', "test.json")
        assert result["rules_found"] == 0
        assert len(result["validation_warnings"]) == 3

    def test_rule_name_fallback(self):
        """Rules without name/id/title get auto-named."""
        result = parse_package('[{"severity": "high"}]', "test.json")
        assert result["rules_found"] == 1
        assert result["rules"][0]["rule_name"] == "rule_0"

    def test_content_hash_is_deterministic(self):
        content = '[{"name": "r1", "x": 1}]'
        r1 = parse_package(content, "a.json")
        r2 = parse_package(content, "b.json")
        assert r1["rules"][0]["content_hash"] == r2["rules"][0]["content_hash"]


class TestParseYaraPackage:
    def test_valid_yara(self):
        content = '''
rule test_rule {
    meta:
        author = "tester"
    strings:
        $s1 = "malware"
    condition:
        $s1
}
'''
        result = parse_package(content, "test.yar")
        assert result["rules_found"] == 1
        assert result["rules"][0]["rule_name"] == "test_rule"
        assert result["validation_errors"] == []

    def test_multiple_yara_rules(self):
        content = '''
rule rule_a { condition: true }
rule rule_b { condition: false }
'''
        result = parse_package(content, "test.yar")
        assert result["rules_found"] == 2

    def test_invalid_yara(self):
        result = parse_package("this is not yara at all {{{", "test.yar")
        assert result["rules_found"] == 0
        assert len(result["validation_errors"]) > 0


class TestParseSigmaPackage:
    def test_valid_sigma(self):
        content = '''
title: Test Sigma Rule
status: test
level: high
logsource:
    category: process_creation
detection:
    selection:
        CommandLine|contains: 'powershell'
    condition: selection
'''
        result = parse_package(content, "test.yml")
        assert result["rules_found"] == 1
        assert result["rules"][0]["rule_name"] == "Test Sigma Rule"
        assert result["validation_errors"] == []

    def test_multi_document_sigma(self):
        content = '''
title: Rule A
status: test
---
title: Rule B
status: experimental
'''
        result = parse_package(content, "test.yml")
        assert result["rules_found"] == 2

    def test_invalid_yaml(self):
        result = parse_package("{{invalid: yaml: [", "test.yml")
        assert result["rules_found"] == 0
        assert len(result["validation_errors"]) > 0

    def test_non_mapping_document(self):
        result = parse_package("- just\n- a\n- list", "test.yml")
        assert result["rules_found"] == 0
        assert len(result["validation_warnings"]) > 0


class TestParsePackageFormatDetection:
    def test_unknown_format_returns_error(self):
        result = parse_package("content", "test.txt")
        assert result["rules_found"] == 0
        assert "Cannot detect format" in result["validation_errors"][0]
