import unittest
from unittest.mock import patch, MagicMock
import json
import argparse
import tempfile
import shutil
from pathlib import Path
from harness.runner import cmd_record_recheck

class TestRecheck(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory
        self.test_dir = tempfile.TemporaryDirectory()
        self.test_dir_path = Path(self.test_dir.name)
        
        # Create fake run directory inside the temp directory
        self.rdir = self.test_dir_path / "run_123"
        self.rdir.mkdir()
        
        # Create dummy recheck files
        self.recheck_json = self.test_dir_path / "recheck.json"
        self.recheck_md = self.test_dir_path / "recheck.md"
        self.recheck_md.write_text("dummy md content", encoding="utf-8")

    def tearDown(self):
        self.test_dir.cleanup()

    @patch('harness.runner.resolve_run_id')
    @patch('harness.runner.get_run_dir_or_bridge')
    @patch('harness.runner.read_manifest')
    @patch('harness.runner.write_manifest')
    def test_cmd_record_recheck_downgrade(self, mock_write_manifest, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id):
        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = self.rdir
        mock_read_manifest.return_value = {
            "outputs": {}
        }
        
        recheck_data = {
            "recheck_results": [
                {
                    "issue_id": "issue_001",
                    "status": "resolved",
                    "recheck_condition": "Both X and Y updated",
                    "atomic_conditions": [
                        {
                            "condition_id": "ac_001",
                            "description": "X updated",
                            "passed": True,
                            "evidence": {
                                "file": "docs/spec.md",
                                "line_start": 1,
                                "line_end": 2,
                                "observed_value": "X set to foo"
                            }
                        },
                        {
                            "condition_id": "ac_002",
                            "description": "Y updated",
                            "passed": False,
                            "evidence": {
                                "file": "docs/spec.md",
                                "line_start": 5,
                                "line_end": 6,
                                "observed_value": "Y not changed"
                            }
                        }
                    ],
                    "finding": "Only X updated",
                    "rationale": "Y was not updated",
                    "action_required": "Update Y"
                }
            ]
        }
        self.recheck_json.write_text(json.dumps(recheck_data), encoding="utf-8")
        
        args = argparse.Namespace(
            run_id="run_123",
            recheck_json=str(self.recheck_json),
            recheck_md=str(self.recheck_md)
        )
        
        cmd_record_recheck(args)
        
        # Verify the saved json has downgraded status
        saved_json_path = self.rdir / "outputs" / "recheck_result.json"
        self.assertTrue(saved_json_path.exists())
        saved_data = json.loads(saved_json_path.read_text(encoding="utf-8"))
        self.assertEqual(saved_data["recheck_results"][0]["status"], "partially_resolved")

    @patch('harness.runner.resolve_run_id')
    @patch('harness.runner.get_run_dir_or_bridge')
    @patch('harness.runner.read_manifest')
    @patch('harness.runner.write_manifest')
    def test_cmd_record_recheck_all_passed(self, mock_write_manifest, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id):
        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = self.rdir
        mock_read_manifest.return_value = {
            "outputs": {}
        }
        
        recheck_data = {
            "recheck_results": [
                {
                    "issue_id": "issue_001",
                    "status": "resolved",
                    "recheck_condition": "Both X and Y updated",
                    "atomic_conditions": [
                        {
                            "condition_id": "ac_001",
                            "description": "X updated",
                            "passed": True,
                            "evidence": {
                                "file": "docs/spec.md",
                                "line_start": 1,
                                "line_end": 2,
                                "observed_value": "X set to foo"
                            }
                        },
                        {
                            "condition_id": "ac_002",
                            "description": "Y updated",
                            "passed": True,
                            "evidence": {
                                "file": "docs/spec.md",
                                "line_start": 5,
                                "line_end": 6,
                                "observed_value": "Y set to bar"
                            }
                        }
                    ],
                    "finding": "Both updated",
                    "rationale": "Both look good",
                    "action_required": "None"
                }
            ]
        }
        self.recheck_json.write_text(json.dumps(recheck_data), encoding="utf-8")
        
        args = argparse.Namespace(
            run_id="run_123",
            recheck_json=str(self.recheck_json),
            recheck_md=str(self.recheck_md)
        )
        
        cmd_record_recheck(args)
        
        saved_json_path = self.rdir / "outputs" / "recheck_result.json"
        self.assertTrue(saved_json_path.exists())
        saved_data = json.loads(saved_json_path.read_text(encoding="utf-8"))
        # normalize_recheck_status maps "resolved" to "resolved_candidate"
        self.assertEqual(saved_data["recheck_results"][0]["status"], "resolved_candidate")

    @patch('harness.runner.resolve_run_id')
    @patch('harness.runner.get_run_dir_or_bridge')
    @patch('harness.runner.read_manifest')
    def test_cmd_record_recheck_missing_atomic_conditions(self, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id):
        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = self.rdir
        mock_read_manifest.return_value = {
            "outputs": {}
        }
        
        # Missing atomic_conditions
        recheck_data = {
            "recheck_results": [
                {
                    "issue_id": "issue_001",
                    "status": "resolved",
                    "recheck_condition": "Both X and Y updated",
                    "finding": "Both updated",
                    "rationale": "Both look good",
                    "action_required": "None"
                }
            ]
        }
        self.recheck_json.write_text(json.dumps(recheck_data), encoding="utf-8")
        
        args = argparse.Namespace(
            run_id="run_123",
            recheck_json=str(self.recheck_json),
            recheck_md=str(self.recheck_md)
        )
        
        with self.assertRaises(SystemExit):
            cmd_record_recheck(args)

    def test_validate_recheck_data_invalid_types(self):
        from harness.runner import validate_recheck_data
        
        # 1. atomic_conditions is not a list
        data1 = {
            "recheck_results": [{
                "issue_id": "issue_001",
                "status": "resolved",
                "recheck_condition": "cond",
                "atomic_conditions": "not a list",
                "finding": "find",
                "rationale": "rat",
                "action_required": "act"
            }]
        }
        with self.assertRaises(SystemExit):
            validate_recheck_data(data1)
            
        # 2. item inside atomic_conditions is not a dict
        data2 = {
            "recheck_results": [{
                "issue_id": "issue_001",
                "status": "resolved",
                "recheck_condition": "cond",
                "atomic_conditions": ["not a dict"],
                "finding": "find",
                "rationale": "rat",
                "action_required": "act"
            }]
        }
        with self.assertRaises(SystemExit):
            validate_recheck_data(data2)

        # 3. condition key is missing
        data3 = {
            "recheck_results": [{
                "issue_id": "issue_001",
                "status": "resolved",
                "recheck_condition": "cond",
                "atomic_conditions": [{"passed": True}],
                "finding": "find",
                "rationale": "rat",
                "action_required": "act"
            }]
        }
        with self.assertRaises(SystemExit):
            validate_recheck_data(data3)

        # 4. passed key is invalid type
        data4 = {
            "recheck_results": [{
                "issue_id": "issue_001",
                "status": "resolved",
                "recheck_condition": "cond",
                "atomic_conditions": [{"condition": "cond", "passed": "not a bool"}],
                "finding": "find",
                "rationale": "rat",
                "action_required": "act"
            }]
        }
        with self.assertRaises(SystemExit):
            validate_recheck_data(data4)

        # 5. recheck_results is empty (minItems: 1 constraint)
        data5 = {
            "recheck_results": []
        }
        with self.assertRaises(SystemExit):
            validate_recheck_data(data5)


class TestRecheckAtomicConditionsV2(unittest.TestCase):
    """Tests for Task 7: stricter atomic_conditions and coverage checks."""

    def _make_valid_entry(self, issue_id="issue_001"):
        """Return a fully valid recheck result entry with evidence."""
        return {
            "issue_id": issue_id,
            "status": "resolved",
            "recheck_condition": "Both X and Y updated",
            "atomic_conditions": [
                {
                    "condition_id": "ac_001",
                    "description": "X was updated",
                    "passed": True,
                    "evidence": {
                        "file": "docs/spec.md",
                        "line_start": 10,
                        "line_end": 12,
                        "observed_value": "X is now set to foo"
                    }
                }
            ],
            "finding": "All conditions met",
            "rationale": "Both X and Y confirmed",
            "action_required": "None"
        }

    def test_validate_raises_on_empty_recheck_results(self):
        """validate_recheck_data should raise SystemExit when recheck_results is empty."""
        from harness.runner import validate_recheck_data
        data = {"recheck_results": []}
        with self.assertRaises(SystemExit):
            validate_recheck_data(data)

    def test_validate_raises_on_empty_atomic_conditions(self):
        """validate_recheck_data should raise SystemExit when atomic_conditions is empty array."""
        from harness.runner import validate_recheck_data
        entry = self._make_valid_entry()
        entry["atomic_conditions"] = []  # violates minItems: 1
        data = {"recheck_results": [entry]}
        with self.assertRaises(SystemExit):
            validate_recheck_data(data)

    def test_validate_raises_on_missing_evidence_field(self):
        """validate_recheck_data should raise SystemExit when atomic_condition is missing evidence."""
        from harness.runner import validate_recheck_data
        entry = self._make_valid_entry()
        # Remove evidence from the atomic condition
        entry["atomic_conditions"] = [
            {
                "condition_id": "ac_001",
                "description": "X was updated",
                "passed": True
                # evidence is missing
            }
        ]
        data = {"recheck_results": [entry]}
        with self.assertRaises(SystemExit):
            validate_recheck_data(data)

    def test_validate_raises_on_evidence_missing_required_subfields(self):
        """validate_recheck_data should raise SystemExit when evidence is missing required subfields."""
        from harness.runner import validate_recheck_data

        # Missing 'file'
        entry = self._make_valid_entry()
        entry["atomic_conditions"][0]["evidence"] = {
            "line_start": 10,
            "line_end": 12,
            "observed_value": "foo"
            # 'file' is missing
        }
        data = {"recheck_results": [entry]}
        with self.assertRaises(SystemExit):
            validate_recheck_data(data)

        # Missing 'observed_value'
        entry2 = self._make_valid_entry()
        entry2["atomic_conditions"][0]["evidence"] = {
            "file": "docs/spec.md",
            "line_start": 10,
            "line_end": 12
            # 'observed_value' is missing
        }
        data2 = {"recheck_results": [entry2]}
        with self.assertRaises(SystemExit):
            validate_recheck_data(data2)

    def test_validate_passes_with_valid_complete_structure(self):
        """validate_recheck_data should succeed with a fully valid complete recheck structure."""
        from harness.runner import validate_recheck_data
        entry = self._make_valid_entry()
        data = {"recheck_results": [entry]}
        # Should not raise
        validate_recheck_data(data)

    @patch('harness.runner.resolve_run_id')
    @patch('harness.runner.get_run_dir_or_bridge')
    @patch('harness.runner.read_manifest')
    @patch('harness.runner.write_manifest')
    def test_cmd_record_recheck_raises_on_missing_coverage(
        self, mock_write_manifest, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id
    ):
        """cmd_record_recheck should raise SystemExit when recheck doesn't cover all issues."""
        import tempfile
        test_dir = tempfile.TemporaryDirectory()
        test_dir_path = Path(test_dir.name)
        rdir = test_dir_path / "run_123"
        rdir.mkdir()

        # Create a merged review with two issues
        merged_review = {
            "issues": [
                {"id": "issue_001", "title": "First issue", "recheck_condition": "X updated"},
                {"id": "issue_002", "title": "Second issue", "recheck_condition": "Y updated"}
            ]
        }
        merged_review_path = test_dir_path / "review_merged.json"
        merged_review_path.write_text(json.dumps(merged_review), encoding="utf-8")

        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = rdir
        mock_read_manifest.return_value = {
            "outputs": {
                "review_merged_json": str(merged_review_path)
            }
        }

        # Recheck only covers issue_001, missing issue_002
        recheck_data = {
            "recheck_results": [
                {
                    "issue_id": "issue_001",
                    "status": "resolved",
                    "recheck_condition": "X updated",
                    "atomic_conditions": [
                        {
                            "condition_id": "ac_001",
                            "description": "X updated",
                            "passed": True,
                            "evidence": {
                                "file": "docs/spec.md",
                                "line_start": 1,
                                "line_end": 2,
                                "observed_value": "X set to foo"
                            }
                        }
                    ],
                    "finding": "Done",
                    "rationale": "OK",
                    "action_required": "None"
                }
            ]
        }
        recheck_json = test_dir_path / "recheck.json"
        recheck_json.write_text(json.dumps(recheck_data), encoding="utf-8")
        recheck_md = test_dir_path / "recheck.md"
        recheck_md.write_text("dummy md", encoding="utf-8")

        args = argparse.Namespace(
            run_id="run_123",
            recheck_json=str(recheck_json),
            recheck_md=str(recheck_md)
        )

        with self.assertRaises(SystemExit) as ctx:
            cmd_record_recheck(args)

        self.assertIn("issue_002", str(ctx.exception))
        test_dir.cleanup()
