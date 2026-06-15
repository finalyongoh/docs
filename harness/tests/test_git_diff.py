import unittest
from unittest.mock import patch, MagicMock
import json
import argparse
import tempfile
import sys
from pathlib import Path
from harness.validators.git_diff import verify_changed_files, get_git_diff_files
from harness.runner import cmd_record_fix

class TestGitDiff(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.test_dir_path = Path(self.test_dir.name)
        self.rdir = self.test_dir_path / "run_123"
        self.rdir.mkdir()
        
        self.fix_json = self.test_dir_path / "fix.json"
        self.fix_json.write_text(json.dumps({
            "fixes": [
                {
                    "change_group_id": "group_001",
                    "suggestion_ids": ["sugg_001"],
                    "change_risk": "auto_fix",
                    "status": "auto_applied",
                    "affected_files": ["artifacts/current/요구사항정의서.md"],
                    "rationale": "minimal mock fix log entry"
                }
            ]
        }), encoding="utf-8")
        self.fix_md = self.test_dir_path / "fix.md"
        self.fix_md.write_text("dummy md content", encoding="utf-8")

    def tearDown(self):
        self.test_dir.cleanup()

    def test_verify_changed_files_valid(self):
        changed = ["artifacts/current/DB_SCHEMA.md"]
        allowed_areas = ["db", "docs_only"]
        self.assertTrue(verify_changed_files(changed, allowed_areas))

    def test_verify_changed_files_invalid(self):
        changed = ["artifacts/current/API_SPEC.md"]
        allowed_areas = ["db"]
        self.assertFalse(verify_changed_files(changed, allowed_areas))

    def test_verify_changed_files_prefix_match(self):
        # Path match vulnerability check
        changed = ["artifacts/current_not_real/DB_SCHEMA.md"]
        allowed_areas = [] # No areas allowed, but file is not in artifacts/current/
        self.assertTrue(verify_changed_files(changed, allowed_areas))

    @patch('subprocess.run')
    def test_get_git_diff_files_error(self, mock_run):
        mock_run.side_effect = Exception("Subprocess error")
        with patch('sys.stderr') as mock_stderr:
            files = get_git_diff_files()
            self.assertEqual(files, [])
            mock_stderr.write.assert_called()

    @patch('harness.runner.resolve_run_id')
    @patch('harness.runner.get_run_dir_or_bridge')
    @patch('harness.runner.read_manifest')
    @patch('harness.runner.write_manifest')
    @patch('harness.runner.get_git_diff_files')
    def test_cmd_record_fix_no_decision_file_docs_only(self, mock_get_diff, mock_write_manifest, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id):
        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = self.rdir
        mock_read_manifest.return_value = {"outputs": {}}
        mock_get_diff.return_value = ["artifacts/current/요구사항정의서.md"]

        args = argparse.Namespace(
            run_id="run_123",
            fix_log_json=str(self.fix_json),
            fix_log_md=str(self.fix_md)
        )
        # Should complete without raising SystemExit because "요구사항정의서.md" is under docs_only
        cmd_record_fix(args)
        self.assertTrue((self.rdir / "outputs" / "fix_log_01.json").exists())

    @patch('harness.runner.resolve_run_id')
    @patch('harness.runner.get_run_dir_or_bridge')
    @patch('harness.runner.read_manifest')
    @patch('harness.runner.write_manifest')
    @patch('harness.runner.get_git_diff_files')
    def test_cmd_record_fix_no_decision_file_auto_fix_allowed(self, mock_get_diff, mock_write_manifest, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id):
        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = self.rdir
        
        # Setup mock review_result.json with an auto_fix suggestion
        review_result_path = self.rdir / "outputs" / "review_result.json"
        review_result_path.parent.mkdir(parents=True, exist_ok=True)
        review_result_path.write_text(json.dumps({
            "suggestions": [
                {
                    "change_risk": "auto_fix",
                    "affected_areas": ["db"]
                }
            ]
        }), encoding="utf-8")

        mock_read_manifest.return_value = {
            "outputs": {
                "review_result_json": {
                    "path": "outputs/review_result.json"
                }
            }
        }
        mock_get_diff.return_value = ["artifacts/current/DB_SCHEMA.md"]

        args = argparse.Namespace(
            run_id="run_123",
            fix_log_json=str(self.fix_json),
            fix_log_md=str(self.fix_md)
        )
        # Should complete without raising SystemExit because of the auto_fix area allowance
        cmd_record_fix(args)
        self.assertTrue((self.rdir / "outputs" / "fix_log_01.json").exists())

    @patch('harness.runner.resolve_run_id')
    @patch('harness.runner.get_run_dir_or_bridge')
    @patch('harness.runner.read_manifest')
    @patch('harness.runner.write_manifest')
    @patch('harness.runner.get_git_diff_files')
    def test_cmd_record_fix_no_decision_file_invalid_diff(self, mock_get_diff, mock_write_manifest, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id):
        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = self.rdir
        mock_read_manifest.return_value = {"outputs": {}}
        # API_SPEC.md requires "api" area, which is not allowed by default
        mock_get_diff.return_value = ["artifacts/current/API_SPEC.md"]

        args = argparse.Namespace(
            run_id="run_123",
            fix_log_json=str(self.fix_json),
            fix_log_md=str(self.fix_md)
        )
        
        with self.assertRaises(SystemExit) as cm:
            cmd_record_fix(args)
        self.assertIn("Unauthorized modification of files detected under git diff", str(cm.exception))

    @patch('harness.runner.resolve_run_id')
    @patch('harness.runner.get_run_dir_or_bridge')
    @patch('harness.runner.read_manifest')
    @patch('harness.runner.write_manifest')
    @patch('harness.runner.get_git_diff_files')
    def test_cmd_record_fix_with_decision_valid_diff(self, mock_get_diff, mock_write_manifest, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id):
        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = self.rdir
        
        # Setup mock review_result.json with suggestion
        review_result_path = self.rdir / "outputs" / "review_result.json"
        review_result_path.parent.mkdir(parents=True, exist_ok=True)
        review_result_path.write_text(json.dumps({
            "suggestions": [
                {
                    "change_group_id": "group_db_spec_alignment",
                    "change_risk": "approval_required",
                    "affected_areas": ["db"]
                }
            ]
        }), encoding="utf-8")

        mock_read_manifest.return_value = {
            "outputs": {
                "review_result_json": {
                    "path": "outputs/review_result.json"
                }
            }
        }
        mock_get_diff.return_value = ["artifacts/current/DB_SCHEMA.md"]

        # Write human_decision.json with approved change group
        decision_path = self.rdir / "human_decision.json"
        decision_path.write_text(json.dumps({
            "final_decisions": [
                {
                    "decision": "change_group_approved",
                    "change_group_id": "group_db_spec_alignment"
                }
            ]
        }), encoding="utf-8")

        args = argparse.Namespace(
            run_id="run_123",
            fix_log_json=str(self.fix_json),
            fix_log_md=str(self.fix_md)
        )
        
        cmd_record_fix(args)
        self.assertTrue((self.rdir / "outputs" / "fix_log_01.json").exists())

    @patch('harness.runner.resolve_run_id')
    @patch('harness.runner.get_run_dir_or_bridge')
    @patch('harness.runner.read_manifest')
    @patch('harness.runner.write_manifest')
    @patch('harness.runner.get_git_diff_files')
    def test_cmd_record_fix_with_decision_invalid_diff(self, mock_get_diff, mock_write_manifest, mock_read_manifest, mock_get_run_dir, mock_resolve_run_id):
        mock_resolve_run_id.return_value = "run_123"
        mock_get_run_dir.return_value = self.rdir
        
        # Setup mock review_result.json with suggestion
        review_result_path = self.rdir / "outputs" / "review_result.json"
        review_result_path.parent.mkdir(parents=True, exist_ok=True)
        review_result_path.write_text(json.dumps({
            "suggestions": [
                {
                    "change_group_id": "group_db_spec_alignment",
                    "change_risk": "approval_required",
                    "affected_areas": ["db"]
                }
            ]
        }), encoding="utf-8")

        mock_read_manifest.return_value = {
            "outputs": {
                "review_result_json": {
                    "path": "outputs/review_result.json"
                }
            }
        }
        # API_SPEC.md is "api" area, but only "db" and "docs_only" (default) are allowed
        mock_get_diff.return_value = ["artifacts/current/API_SPEC.md"]

        # Write human_decision.json with approved change group
        decision_path = self.rdir / "human_decision.json"
        decision_path.write_text(json.dumps({
            "final_decisions": [
                {
                    "decision": "change_group_approved",
                    "change_group_id": "group_db_spec_alignment"
                }
            ]
        }), encoding="utf-8")

        args = argparse.Namespace(
            run_id="run_123",
            fix_log_json=str(self.fix_json),
            fix_log_md=str(self.fix_md)
        )
        
        with self.assertRaises(SystemExit) as cm:
            cmd_record_fix(args)
        self.assertIn("Unauthorized modification of files detected under git diff", str(cm.exception))
