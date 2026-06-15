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
                        {"condition": "X updated", "passed": True},
                        {"condition": "Y updated", "passed": False}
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
                        {"condition": "X updated", "passed": True},
                        {"condition": "Y updated", "passed": True}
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
