import hashlib
import json
import subprocess
import tempfile
import argparse
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from harness.validators.git_diff import get_git_diff_files, verify_changed_files
from harness.runner import cmd_record_fix


def sha256_of(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


class TestGetGitDiffFiles(unittest.TestCase):
    """Tests for get_git_diff_files(repo_root)."""

    def test_raises_on_subprocess_failure(self):
        """get_git_diff_files() must raise SystemExit when git status fails."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            # CalledProcessError is raised when check=True and returncode != 0
            err = subprocess.CalledProcessError(128, "git", stderr="fatal: not a git repository")
            with patch("subprocess.run", side_effect=err):
                with self.assertRaises(SystemExit) as ctx:
                    get_git_diff_files(repo_root)
                self.assertIn("git status failed", str(ctx.exception))

    def test_raises_when_git_not_found(self):
        """get_git_diff_files() must raise SystemExit when git binary is missing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            with patch("subprocess.run", side_effect=FileNotFoundError()):
                with self.assertRaises(SystemExit) as ctx:
                    get_git_diff_files(repo_root)
                self.assertIn("git", str(ctx.exception).lower())

    def test_returns_list_of_files(self):
        """get_git_diff_files() returns parsed file list on success."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            mock_result = MagicMock()
            # NUL-separated porcelain output (two entries)
            mock_result.stdout = " M artifacts/current/foo.md\x00?? harness/bar.py\x00"
            with patch("subprocess.run", return_value=mock_result):
                files = get_git_diff_files(repo_root)
            self.assertIn("artifacts/current/foo.md", files)
            self.assertIn("harness/bar.py", files)


class TestVerifyChangedFiles(unittest.TestCase):
    """Tests for verify_changed_files(repo_root) using new fail-closed contract."""

    def test_raises_when_file_outside_artifacts_current(self):
        """verify_changed_files() must raise SystemExit if any file outside artifacts/current/ changed."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            with patch("harness.validators.git_diff.get_git_diff_files",
                       return_value=["harness/runner.py"]):
                with self.assertRaises(SystemExit) as ctx:
                    verify_changed_files(repo_root)
                self.assertIn("Unauthorized", str(ctx.exception))

    def test_passes_when_only_artifacts_current_changed(self):
        """verify_changed_files() returns True when all changes are inside artifacts/current/."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            with patch("harness.validators.git_diff.get_git_diff_files",
                       return_value=["artifacts/current/요구사항정의서.md"]):
                result = verify_changed_files(repo_root)
            self.assertTrue(result)

    def test_passes_when_no_files_changed(self):
        """verify_changed_files() returns True when nothing has changed."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            with patch("harness.validators.git_diff.get_git_diff_files",
                       return_value=[]):
                result = verify_changed_files(repo_root)
            self.assertTrue(result)

    def test_raises_on_mixed_files(self):
        """verify_changed_files() raises SystemExit if even one file is outside artifacts/current/."""
        with tempfile.TemporaryDirectory() as tmpdir:
            repo_root = Path(tmpdir)
            with patch("harness.validators.git_diff.get_git_diff_files",
                       return_value=["artifacts/current/ok.md", "harness/runner.py"]):
                with self.assertRaises(SystemExit):
                    verify_changed_files(repo_root)


class TestCmdRecordFixHashVerification(unittest.TestCase):
    """Tests for sha256 hash verification gates in cmd_record_fix."""

    def _make_args(self, fix_json_path, fix_md_path, run_id="run_test"):
        return argparse.Namespace(
            run_id=run_id,
            fix_log_json=str(fix_json_path),
            fix_log_md=str(fix_md_path),
        )

    def _base_patches(self, rdir, mock_diff_return=None, baseline_sha="b" * 64):
        """Return patch context managers for standard boilerplate mocks."""
        if mock_diff_return is None:
            mock_diff_return = []
        outputs = rdir / "outputs"
        outputs.mkdir(exist_ok=True)
        review_json = outputs / "review_result.json"
        review_json.write_text(json.dumps({
            "issues": [],
            "suggestions": [{
                "id": "s1",
                "linked_issue_id": "i1",
                "target_artifact": "foo.md",
                "allowed_files": ["artifacts/current/foo.md"],
                "change_type": "명확화",
                "proposed_change": "change",
                "example": "example",
                "rationale": "rationale",
                "expected_effect": "effect",
                "recheck_condition": "condition",
                "change_risk": "auto_fix",
                "change_group_id": "g1",
                "risk_reason": "reason",
                "affected_areas": ["docs_only"],
                "requires_human_approval": False,
            }]
        }), encoding="utf-8")
        manifest = {
            "outputs": {
                "review_result_json": {
                    "path": "outputs/review_result.json",
                    "sha256": sha256_of(review_json.read_bytes()),
                }
            },
            "fix_baseline": [{
                "name": "foo.md",
                "path": "artifacts/current/foo.md",
                "source_path": "artifacts/current/foo.md",
                "sha256": baseline_sha,
            }],
            "fixes": [],
        }
        return [
            patch("harness.runner.resolve_run_id", return_value="run_test"),
            patch("harness.runner.get_run_dir_or_bridge", return_value=rdir),
            patch("harness.runner.read_manifest", return_value=manifest),
            patch("harness.runner.write_manifest"),
            patch("harness.runner.get_git_diff_files", return_value=mock_diff_return),
            patch("harness.runner.verify_changed_files", return_value=True),
        ]

    def test_fails_when_fixes_list_is_empty(self):
        """cmd_record_fix must raise SystemExit when fixes list has 0 entries."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            rdir = tmpdir / "run_test"
            rdir.mkdir()

            fix_json = tmpdir / "fix.json"
            fix_json.write_text(json.dumps({
                "baseline_id": "legacy_fix_baseline",
                "fixes": []  # empty!
            }), encoding="utf-8")
            fix_md = tmpdir / "fix.md"
            fix_md.write_text("dummy", encoding="utf-8")

            patches = self._base_patches(rdir)
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5]:
                with self.assertRaises(SystemExit) as ctx:
                    cmd_record_fix(self._make_args(fix_json, fix_md))
            self.assertIn("at least 1 fix", str(ctx.exception))

    def test_fails_when_before_sha_equals_after_sha(self):
        """cmd_record_fix must raise SystemExit when before_sha256 == after_sha256."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            rdir = tmpdir / "run_test"
            rdir.mkdir()

            same_hash = "a" * 64
            fix_json = tmpdir / "fix.json"
            fix_json.write_text(json.dumps({
                "baseline_id": "legacy_fix_baseline",
                "fixes": [{
                    "change_group_id": "g1",
                    "suggestion_ids": ["s1"],
                    "change_risk": "auto_fix",
                    "status": "auto_applied",
                    "affected_files": [{
                        "path": "artifacts/current/foo.md",
                        "before_sha256": same_hash,
                        "after_sha256": same_hash,  # same as before!
                    }],
                    "rationale": "test"
                }]
            }), encoding="utf-8")
            fix_md = tmpdir / "fix.md"
            fix_md.write_text("dummy", encoding="utf-8")

            patches = self._base_patches(rdir, baseline_sha=same_hash)
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5]:
                with self.assertRaises(SystemExit) as ctx:
                    cmd_record_fix(self._make_args(fix_json, fix_md))
            self.assertIn("before_sha256 == after_sha256", str(ctx.exception))

    def test_fails_when_after_sha_does_not_match_disk(self):
        """cmd_record_fix must raise SystemExit when after_sha256 doesn't match actual file hash."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            rdir = tmpdir / "run_test"
            rdir.mkdir()

            # Create an actual file on disk
            actual_file = tmpdir / "artifacts" / "current" / "foo.md"
            actual_file.parent.mkdir(parents=True, exist_ok=True)
            actual_content = b"actual file content on disk"
            actual_file.write_bytes(actual_content)
            actual_sha = sha256_of(actual_content)

            before_sha = "b" * 64
            wrong_after_sha = "c" * 64  # does NOT match actual file
            assert wrong_after_sha != actual_sha

            fix_json = tmpdir / "fix.json"
            fix_json.write_text(json.dumps({
                "baseline_id": "legacy_fix_baseline",
                "fixes": [{
                    "change_group_id": "g1",
                    "suggestion_ids": ["s1"],
                    "change_risk": "auto_fix",
                    "status": "auto_applied",
                    "affected_files": [{
                        "path": "artifacts/current/foo.md",
                        "before_sha256": before_sha,
                        "after_sha256": wrong_after_sha,
                    }],
                    "rationale": "test"
                }]
            }), encoding="utf-8")
            fix_md = tmpdir / "fix.md"
            fix_md.write_text("dummy", encoding="utf-8")

            # Patch root_dir() to point to tmpdir so the file lookup works
            patches = self._base_patches(rdir, baseline_sha=before_sha)
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5]:
                with patch("harness.runner.root_dir", return_value=tmpdir):
                    with self.assertRaises(SystemExit) as ctx:
                        cmd_record_fix(self._make_args(fix_json, fix_md))
            self.assertIn("after_sha256 mismatch", str(ctx.exception))

    def test_passes_when_after_sha_matches_disk(self):
        """cmd_record_fix must succeed when after_sha256 matches the actual file on disk."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            rdir = tmpdir / "run_test"
            rdir.mkdir()

            actual_content = b"correct content after fix"
            actual_file = tmpdir / "artifacts" / "current" / "foo.md"
            actual_file.parent.mkdir(parents=True, exist_ok=True)
            actual_file.write_bytes(actual_content)
            correct_after_sha = sha256_of(actual_content)

            before_sha = "b" * 64  # different from after

            fix_json = tmpdir / "fix.json"
            fix_json.write_text(json.dumps({
                "baseline_id": "legacy_fix_baseline",
                "fixes": [{
                    "change_group_id": "g1",
                    "suggestion_ids": ["s1"],
                    "change_risk": "auto_fix",
                    "status": "auto_applied",
                    "affected_files": [{
                        "path": "artifacts/current/foo.md",
                        "before_sha256": before_sha,
                        "after_sha256": correct_after_sha,
                    }],
                    "rationale": "test"
                }]
            }), encoding="utf-8")
            fix_md = tmpdir / "fix.md"
            fix_md.write_text("dummy", encoding="utf-8")

            patches = self._base_patches(rdir, baseline_sha=before_sha)
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5]:
                with patch("harness.runner.root_dir", return_value=tmpdir):
                    # Should NOT raise
                    cmd_record_fix(self._make_args(fix_json, fix_md))

    def test_passes_when_no_affected_files_sha_entries(self):
        """cmd_record_fix succeeds with fix entries that have no per-file sha fields (legacy)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir = Path(tmpdir)
            rdir = tmpdir / "run_test"
            rdir.mkdir()

            fix_json = tmpdir / "fix.json"
            fix_json.write_text(json.dumps({
                "baseline_id": "legacy_fix_baseline",
                "fixes": [{
                    "change_group_id": "g1",
                    "suggestion_ids": ["s1"],
                    "change_risk": "auto_fix",
                    "status": "auto_applied",
                    "affected_files": [],  # no files = no hash checks
                    "rationale": "test"
                }]
            }), encoding="utf-8")
            fix_md = tmpdir / "fix.md"
            fix_md.write_text("dummy", encoding="utf-8")

            patches = self._base_patches(rdir)
            with patches[0], patches[1], patches[2], patches[3], patches[4], patches[5]:
                # Should NOT raise
                cmd_record_fix(self._make_args(fix_json, fix_md))


# ---------------------------------------------------------------------------
# Legacy tests kept for backward-compatibility of the old call patterns
# These test the *new* behavior via the new runner.py integration
# ---------------------------------------------------------------------------

class TestCmdRecordFixGitDiffIntegration(unittest.TestCase):
    """Integration tests for cmd_record_fix git-diff gate (porcelain)."""

    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.test_dir_path = Path(self.test_dir.name)
        self.rdir = self.test_dir_path / "run_123"
        self.rdir.mkdir()
        artifact = self.test_dir_path / "artifacts" / "current" / "요구사항정의서.md"
        artifact.parent.mkdir(parents=True)
        artifact.write_text("after", encoding="utf-8")
        self.after_sha = sha256_of(artifact.read_bytes())
        self.before_sha = "baseline"
        outputs = self.rdir / "outputs"
        outputs.mkdir()
        review_json = outputs / "review_result.json"
        review_json.write_text(json.dumps({
            "issues": [],
            "suggestions": [{
                "id": "sugg_001",
                "linked_issue_id": "issue_001",
                "target_artifact": "요구사항정의서.md",
                "allowed_files": ["artifacts/current/요구사항정의서.md"],
                "change_type": "명확화",
                "proposed_change": "change",
                "example": "example",
                "rationale": "rationale",
                "expected_effect": "effect",
                "recheck_condition": "condition",
                "change_risk": "auto_fix",
                "change_group_id": "group_001",
                "risk_reason": "reason",
                "affected_areas": ["docs_only"],
                "requires_human_approval": False,
            }]
        }), encoding="utf-8")
        self.manifest = {
            "outputs": {
                "review_result_json": {
                    "path": "outputs/review_result.json",
                    "sha256": sha256_of(review_json.read_bytes()),
                }
            },
            "fix_baseline": [{
                "name": "요구사항정의서.md",
                "path": "artifacts/current/요구사항정의서.md",
                "source_path": "artifacts/current/요구사항정의서.md",
                "sha256": self.before_sha,
            }],
            "fixes": [],
        }

        self.fix_json = self.test_dir_path / "fix.json"
        self.fix_json.write_text(json.dumps({
            "baseline_id": "legacy_fix_baseline",
            "fixes": [{
                "change_group_id": "group_001",
                "suggestion_ids": ["sugg_001"],
                "change_risk": "auto_fix",
                "status": "auto_applied",
                "affected_files": [{
                    "path": "artifacts/current/요구사항정의서.md",
                    "before_sha256": self.before_sha,
                    "after_sha256": self.after_sha,
                }],
                "rationale": "minimal mock fix log entry"
            }]
        }), encoding="utf-8")
        self.fix_md = self.test_dir_path / "fix.md"
        self.fix_md.write_text("dummy md content", encoding="utf-8")

    def tearDown(self):
        self.test_dir.cleanup()

    @patch("harness.runner.resolve_run_id", return_value="run_123")
    @patch("harness.runner.write_manifest")
    @patch("harness.runner.read_manifest")
    @patch("harness.validators.git_diff.get_git_diff_files",
           return_value=["artifacts/current/요구사항정의서.md"])
    @patch("harness.runner.get_git_diff_files",
           return_value=["artifacts/current/요구사항정의서.md"])
    def test_record_fix_allowed_file(self, mock_runner_diff, mock_validator_diff, mock_manifest, mock_write, mock_run_id):
        """Files inside artifacts/current/ are allowed — cmd_record_fix should succeed."""
        mock_manifest.return_value = self.manifest
        with patch("harness.runner.get_run_dir_or_bridge", return_value=self.rdir), \
             patch("harness.runner.root_dir", return_value=self.test_dir_path):
            args = argparse.Namespace(
                run_id="run_123",
                fix_log_json=str(self.fix_json),
                fix_log_md=str(self.fix_md),
            )
            cmd_record_fix(args)
        self.assertTrue((self.rdir / "outputs" / "fix_log_01.json").exists())

    @patch("harness.runner.resolve_run_id", return_value="run_123")
    @patch("harness.runner.write_manifest")
    @patch("harness.runner.read_manifest")
    @patch("harness.validators.git_diff.get_git_diff_files",
           return_value=["harness/runner.py"])
    @patch("harness.runner.get_git_diff_files",
           return_value=["harness/runner.py"])
    def test_record_fix_unauthorized_file_raises(self, mock_runner_diff, mock_validator_diff, mock_manifest, mock_write, mock_run_id):
        """Files outside artifacts/current/ cause cmd_record_fix to raise SystemExit."""
        mock_manifest.return_value = self.manifest
        with patch("harness.runner.get_run_dir_or_bridge", return_value=self.rdir), \
             patch("harness.runner.root_dir", return_value=self.test_dir_path):
            args = argparse.Namespace(
                run_id="run_123",
                fix_log_json=str(self.fix_json),
                fix_log_md=str(self.fix_md),
            )
            with self.assertRaises(SystemExit) as ctx:
                cmd_record_fix(args)
        self.assertIn("Unauthorized", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
