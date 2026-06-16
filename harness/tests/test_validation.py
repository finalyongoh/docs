import sys
from unittest import mock
import unittest
from harness.runner import validate_review_data

class TestValidation(unittest.TestCase):
    def test_validate_review_data_valid(self):
        data = {
            "issues": [
                {
                    "id": "issue_001",
                    "category": "문제",
                    "severity": "Critical",
                    "view": "충분성",
                    "location": {
                        "file": "시스템설계서.md",
                        "line_start": 10,
                        "line_end": 12,
                        "text_snippet": "snippet"
                    },
                    "summary": "summary",
                    "reason": "reason",
                    "impact": "impact",
                    "recommendation": "recommendation",
                    "evidence": ["snippet"],
                    "recheck_condition": "condition"
                }
            ],
            "suggestions": [
                {
                    "id": "suggestion_001",
                    "linked_issue_id": "issue_001",
                    "target_artifact": "시스템설계서.md",
                    "allowed_files": ["artifacts/current/시스템설계서.md"],
                    "change_type": "추가",
                    "proposed_change": "change",
                    "example": "example",
                    "rationale": "rationale",
                    "expected_effect": "effect",
                    "recheck_condition": "condition",
                    "change_risk": "auto_fix",
                    "change_group_id": "group_001",
                    "risk_reason": "reason",
                    "affected_areas": ["docs_only"],
                    "requires_human_approval": False
                }
            ]
        }
        # Should not raise any exception
        validate_review_data(data)

    def test_validate_review_data_legacy(self):
        data = {
            "issues": [
                {
                    "id": "issue_001",
                    "category": "문제",
                    "severity": "Critical",
                    "view": "충분성",
                    "location": "시스템설계서.md > 3. 요구사항 반영 현황",
                    "summary": "summary",
                    "reason": "reason",
                    "impact": "impact",
                    "recommendation": "recommendation",
                    "recheck_condition": "condition"
                }
            ],
            "suggestions": [
                {
                    "id": "suggestion_001",
                    "linked_issue_id": "issue_001",
                    "target_artifact": "시스템설계서.md",
                    "allowed_files": ["artifacts/current/시스템설계서.md"],
                    "change_type": "추가",
                    "proposed_change": "change",
                    "example": "example",
                    "rationale": "rationale",
                    "expected_effect": "effect",
                    "recheck_condition": "condition",
                    "change_risk": "auto_fix",
                    "change_group_id": "group_001",
                    "risk_reason": "reason",
                    "affected_areas": ["docs_only"],
                    "requires_human_approval": False
                }
            ]
        }
        # With allow_legacy_defaults=True, it should normalize location string to dict
        validate_review_data(data, allow_legacy_defaults=True)
        self.assertIsInstance(data["issues"][0]["location"], dict)
        self.assertEqual(data["issues"][0]["location"]["file"], "시스템설계서.md > 3. 요구사항 반영 현황")

    def test_validate_review_data_invalid_location_type(self):
        data = {
            "issues": [
                {
                    "id": "issue_001",
                    "category": "문제",
                    "severity": "Critical",
                    "view": "충분성",
                    "location": "not a dict",
                    "summary": "summary",
                    "reason": "reason",
                    "impact": "impact",
                    "recommendation": "recommendation",
                    "recheck_condition": "condition"
                }
            ],
            "suggestions": []
        }
        with self.assertRaises(SystemExit):
            validate_review_data(data, allow_legacy_defaults=False)

    def test_validate_review_data_missing_evidence(self):
        data = {
            "issues": [
                {
                    "id": "issue_001",
                    "category": "문제",
                    "severity": "Critical",
                    "view": "충분성",
                    "location": {
                        "file": "시스템설계서.md",
                        "line_start": 10,
                        "line_end": 12,
                        "text_snippet": "snippet"
                    },
                    "summary": "summary",
                    "reason": "reason",
                    "impact": "impact",
                    "recommendation": "recommendation",
                    "recheck_condition": "condition"
                    # evidence is missing!
                }
            ],
            "suggestions": []
        }
        with self.assertRaises(SystemExit):
            validate_review_data(data)

    def test_validate_review_data_evidence_not_array(self):
        data = {
            "issues": [
                {
                    "id": "issue_001",
                    "category": "문제",
                    "severity": "Critical",
                    "view": "충분성",
                    "location": {
                        "file": "시스템설계서.md",
                        "line_start": 10,
                        "line_end": 12,
                        "text_snippet": "snippet"
                    },
                    "summary": "summary",
                    "reason": "reason",
                    "impact": "impact",
                    "recommendation": "recommendation",
                    "recheck_condition": "condition",
                    "evidence": "not an array"
                }
            ],
            "suggestions": []
        }
        with self.assertRaises(SystemExit):
            validate_review_data(data)

    def test_validate_review_data_invalid_line_start_less_than_one(self):
        data = {
            "issues": [
                {
                    "id": "issue_001",
                    "category": "문제",
                    "severity": "Critical",
                    "view": "충분성",
                    "location": {
                        "file": "시스템설계서.md",
                        "line_start": 0,  # < 1
                        "line_end": 12,
                        "text_snippet": "snippet"
                    },
                    "summary": "summary",
                    "reason": "reason",
                    "impact": "impact",
                    "recommendation": "recommendation",
                    "recheck_condition": "condition",
                    "evidence": ["evidence"]
                }
            ],
            "suggestions": []
        }
        with self.assertRaises(SystemExit):
            validate_review_data(data)

    def test_validate_review_data_invalid_line_start_not_integer(self):
        data = {
            "issues": [
                {
                    "id": "issue_001",
                    "category": "문제",
                    "severity": "Critical",
                    "view": "충분성",
                    "location": {
                        "file": "시스템설계서.md",
                        "line_start": "10",  # not an integer
                        "line_end": 12,
                        "text_snippet": "snippet"
                    },
                    "summary": "summary",
                    "reason": "reason",
                    "impact": "impact",
                    "recommendation": "recommendation",
                    "recheck_condition": "condition",
                    "evidence": ["evidence"]
                }
            ],
            "suggestions": []
        }
        with self.assertRaises(SystemExit):
            validate_review_data(data)

    def test_validate_review_data_line_end_less_than_line_start(self):
        data = {
            "issues": [
                {
                    "id": "issue_001",
                    "category": "문제",
                    "severity": "Critical",
                    "view": "충분성",
                    "location": {
                        "file": "시스템설계서.md",
                        "line_start": 15,
                        "line_end": 10,  # line_end < line_start
                        "text_snippet": "snippet"
                    },
                    "summary": "summary",
                    "reason": "reason",
                    "impact": "impact",
                    "recommendation": "recommendation",
                    "recheck_condition": "condition",
                    "evidence": ["evidence"]
                }
            ],
            "suggestions": []
        }
        with self.assertRaises(SystemExit):
            validate_review_data(data)

    def test_validate_review_data_correct_properties_pass(self):
        data = {
            "issues": [
                {
                    "id": "issue_001",
                    "category": "문제",
                    "severity": "Critical",
                    "view": "충분성",
                    "location": {
                        "file": "시스템설계서.md",
                        "line_start": 10,
                        "line_end": 12,
                        "text_snippet": "snippet"
                    },
                    "summary": "summary",
                    "reason": "reason",
                    "impact": "impact",
                    "recommendation": "recommendation",
                    "recheck_condition": "condition",
                    "evidence": ["some evidence"]
                }
            ],
            "suggestions": [
                {
                    "id": "suggestion_001",
                    "linked_issue_id": "issue_001",
                    "target_artifact": "시스템설계서.md",
                    "allowed_files": ["artifacts/current/시스템설계서.md"],
                    "change_type": "추가",
                    "proposed_change": "change",
                    "example": "example",
                    "rationale": "rationale",
                    "expected_effect": "effect",
                    "recheck_condition": "condition",
                    "change_risk": "auto_fix",
                    "change_group_id": "group_001",
                    "risk_reason": "reason",
                    "affected_areas": ["docs_only"],
                    "requires_human_approval": False
                }
            ]
        }
        # Should pass without raising exception
        validate_review_data(data)

    def test_validate_review_data_legacy_non_dict_issue(self):
        data = {
            "issues": [
                "not a dict"
            ],
            "suggestions": []
        }
        with self.assertRaises(SystemExit):
            validate_review_data(data, allow_legacy_defaults=True)

    def test_validate_review_data_legacy_non_dict_suggestion(self):
        data = {
            "issues": [],
            "suggestions": [
                "not a dict"
            ]
        }
        with self.assertRaises(SystemExit):
            validate_review_data(data, allow_legacy_defaults=True)


class TestDependencyGuard(unittest.TestCase):
    def test_jsonschema_import_failure(self):
        original_runner = sys.modules.get('harness.runner')
        try:
            with mock.patch.dict(sys.modules, {'jsonschema': None}):
                if 'harness.runner' in sys.modules:
                    del sys.modules['harness.runner']
                
                # Import should succeed now without raising SystemExit at import time
                from harness.runner import main, jsonschema as runner_jsonschema
                self.assertIsNone(runner_jsonschema)
                
                # Running main should raise SystemExit
                with self.assertRaises(SystemExit) as cm:
                    main(["--help"])
                
                self.assertIn("jsonschema", str(cm.exception))
                self.assertIn("not installed", str(cm.exception))
        finally:
            if original_runner is not None:
                sys.modules['harness.runner'] = original_runner
