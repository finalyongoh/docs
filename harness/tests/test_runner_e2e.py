import json
import shutil
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import MagicMock, patch

from harness.runner import main


# ---------------------------------------------------------------------------
# Minimal valid review JSON that passes schema + semantic validation
# ---------------------------------------------------------------------------
MINIMAL_ISSUE = {
    "id": "e2e_issue_1",
    "category": "문제",
    "severity": "Minor",
    "view": "명확성",
    "location": {
        "file": "시스템정의서.md",
        "line_start": 1,
        "line_end": 1,
        "text_snippet": "snippet",
    },
    "summary": "E2E test issue",
    "reason": "reason",
    "impact": "impact",
    "recommendation": "recommendation",
    "evidence": ["evidence1"],
    "recheck_condition": "condition",
}

MINIMAL_SUGGESTION = {
    "id": "e2e_fix_1",
    "linked_issue_id": "e2e_issue_1",
    "target_artifact": "시스템정의서.md",
    "allowed_files": ["artifacts/current/시스템정의서.md"],
    "change_type": "명확화",
    "proposed_change": "proposed change",
    "example": "example",
    "rationale": "rationale",
    "expected_effect": "effect",
    "recheck_condition": "condition",
    "change_risk": "auto_fix",
    "change_group_id": "group_1",
    "risk_reason": "reason",
    "affected_areas": ["docs_only"],
    "requires_human_approval": False,
}

MINIMAL_REVIEW_DATA = {
    "issues": [MINIMAL_ISSUE],
    "suggestions": [MINIMAL_SUGGESTION],
}


# ---------------------------------------------------------------------------
# Helper to build a temp root directory with all required harness scaffolding
# ---------------------------------------------------------------------------
def _make_temp_root() -> Path:
    """Create a temp directory with the minimal harness structure required."""
    tmp = Path(tempfile.mkdtemp())

    real_schemas = Path(__file__).resolve().parent.parent / "schemas"
    shutil.copytree(real_schemas, tmp / "harness" / "schemas")

    # policies / criteria — scope limited to the single artifact we provide
    policies_dir = tmp / "harness" / "policies"
    policies_dir.mkdir(parents=True)
    criteria_path = policies_dir / "criteria_v1.0.yaml"
    criteria_path.write_text(
        "criteria_version: '1.0'\nreview_scope:\n  - 시스템정의서.md\n",
        encoding="utf-8",
    )

    # prompts (minimal stubs so prompt_path() doesn't raise)
    prompts_dir = tmp / "harness" / "prompts"
    prompts_dir.mkdir(parents=True)
    for fname in ["reviewer_v1.md", "fix_suggester_v1.md", "rechecker_v2.md", "criteria_improver_v1.md"]:
        (prompts_dir / fname).write_text(f"# {fname}", encoding="utf-8")

    # artifacts/current with at least one reviewable file
    artifact_dir = tmp / "artifacts" / "current"
    artifact_dir.mkdir(parents=True)
    (artifact_dir / "시스템정의서.md").write_text("# 시스템정의서\n내용\n", encoding="utf-8")

    # harness/runs dir
    (tmp / "harness" / "runs").mkdir(parents=True)

    return tmp


class TestRunnerE2E(unittest.TestCase):
    """End-to-end integration tests for the harness runner."""

    def setUp(self):
        self.root = _make_temp_root()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    # ------------------------------------------------------------------
    # Helper: write a minimal review JSON file to a temp path
    # ------------------------------------------------------------------
    def _write_review_json(self, data: dict | None = None) -> Path:
        data = data or MINIMAL_REVIEW_DATA
        p = self.root / "tmp_review.json"
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def _write_review_md(self) -> Path:
        p = self.root / "tmp_review.md"
        p.write_text("# Review\nOK", encoding="utf-8")
        return p

    def _write_fix_plan_md(self) -> Path:
        p = self.root / "tmp_fix_plan.md"
        p.write_text("# Fix Plan\nOK", encoding="utf-8")
        return p

    def _write_fix_log_json(
        self,
        before_sha: str,
        after_sha: str,
        path: str = "artifacts/current/시스템정의서.md",
        baseline_id: str | None = "fix_01",
    ) -> Path:
        data = {
            "fixes": [
                {
                    "change_group_id": "group_1",
                    "suggestion_ids": ["e2e_fix_1"],
                    "change_risk": "auto_fix",
                    "status": "auto_applied",
                    "affected_files": [
                        {
                            "path": path,
                            "before_sha256": before_sha,
                            "after_sha256": after_sha,
                        }
                    ],
                    "rationale": "updated artifact",
                }
            ]
        }
        if baseline_id is not None:
            data["baseline_id"] = baseline_id
        p = self.root / "tmp_fix_log.json"
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def _write_fix_log_md(self) -> Path:
        p = self.root / "tmp_fix_log.md"
        p.write_text("# Fix Log\nOK", encoding="utf-8")
        return p

    def _write_recheck_json(self, issue_id: str = "e2e_issue_1") -> Path:
        data = {
            "recheck_results": [
                {
                    "issue_id": issue_id,
                    "status": "resolved",
                    "recheck_condition": "condition",
                    "atomic_conditions": [
                        {
                            "condition_id": "condition_1",
                            "description": "condition",
                            "passed": True,
                            "evidence": {
                                "file": "시스템정의서.md",
                                "line_start": 1,
                                "line_end": 1,
                                "observed_value": "updated",
                            },
                        }
                    ],
                    "finding": "resolved",
                    "rationale": "all conditions passed",
                    "action_required": "none",
                }
            ]
        }
        p = self.root / "tmp_recheck.json"
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def _write_recheck_json_data(self, data: dict) -> Path:
        p = self.root / "tmp_recheck.json"
        p.write_text(json.dumps(data), encoding="utf-8")
        return p

    def _write_recheck_md(self) -> Path:
        p = self.root / "tmp_recheck.md"
        p.write_text("# Recheck\nOK", encoding="utf-8")
        return p

    def _prepare_merged_review_and_fix_packet(self, run_id: str) -> tuple[Path, dict]:
        main(["prepare-review", "--run-id", run_id])
        main([
            "record-review",
            "--run-id", run_id,
            "--pass-name", "product",
            "--review-json", str(self._write_review_json()),
            "--review-md", str(self._write_review_md()),
            "--fix-plan-md", str(self._write_fix_plan_md()),
        ])
        main(["merge-review", "--run-id", run_id])
        main(["prepare-fix", "--run-id", run_id])
        rdir = self.root / "harness" / "runs" / run_id
        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        return rdir, manifest

    # ------------------------------------------------------------------
    # Test 1: Full lifecycle – product-only pass
    # ------------------------------------------------------------------
    @patch("harness.runner.root_dir")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_full_lifecycle_product_pass_only(
        self, mock_enum_check, mock_preflight, mock_root_dir
    ):
        """prepare-review → record-review (product) → merge-review succeeds end-to-end."""
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_1"

        # Step 1: prepare-review
        main(["prepare-review", "--run-id", run_id])

        rdir = self.root / "harness" / "runs" / run_id
        self.assertTrue(rdir.exists(), "Run directory must be created")
        self.assertTrue((rdir / "manifest.json").exists(), "manifest.json must exist")

        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["run_id"], run_id)
        self.assertEqual(manifest["status"], "review_prepared")

        # The criteria_path in the manifest must resolve to criteria_v1.0.yaml
        self.assertIn("criteria", manifest)

        # Step 2: record-review --pass-name product
        review_json = self._write_review_json()
        review_md = self._write_review_md()
        fix_plan = self._write_fix_plan_md()

        main([
            "record-review",
            "--run-id", run_id,
            "--pass-name", "product",
            "--review-json", str(review_json),
            "--review-md", str(review_md),
            "--fix-plan-md", str(fix_plan),
        ])

        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "product_review_recorded")
        self.assertIn("review_product_json", manifest["outputs"])

        # Step 3: merge-review — should succeed because only one pass was recorded
        #         and work_packets only contains review_product
        main(["merge-review", "--run-id", run_id])

        # Verify merged output exists and has correct structure
        merged_json_path = rdir / "outputs" / "review_merged.json"
        self.assertTrue(merged_json_path.exists(), "review_merged.json must exist")

        merged_data = json.loads(merged_json_path.read_text(encoding="utf-8"))
        self.assertIn("issues", merged_data)
        self.assertIn("suggestions", merged_data)
        self.assertIsInstance(merged_data["issues"], list)
        self.assertIsInstance(merged_data["suggestions"], list)

        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "review_merged")
        self.assertIn("review_merged_json", manifest["outputs"])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_prepare_fix_records_fix_baseline(
        self, mock_enum_check, mock_preflight, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        rdir, manifest = self._prepare_merged_review_and_fix_packet("run_e2e_fix_baseline")

        baselines = manifest.get("fix_baselines")
        self.assertIsInstance(baselines, list)
        self.assertEqual(len(baselines), 1)
        baseline = baselines[0]
        self.assertEqual(baseline["baseline_id"], "fix_01")
        self.assertEqual(baseline["files"][0]["source_path"], "artifacts/current/시스템정의서.md")
        self.assertEqual(
            baseline["files"][0]["sha256"],
            manifest["inputs"][0]["sha256"],
        )

    @patch("harness.runner.root_dir")
    @patch("harness.runner.verify_changed_files")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_record_fix_rejects_before_hash_mismatch(
        self, mock_enum_check, mock_preflight, mock_verify_changed_files, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        rdir, manifest = self._prepare_merged_review_and_fix_packet("run_e2e_hash_mismatch")
        artifact = self.root / "artifacts" / "current" / "시스템정의서.md"
        artifact.write_text("# 시스템정의서\n수정\n", encoding="utf-8")
        after_sha = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()

        with self.assertRaises(SystemExit):
            main([
                "record-fix",
                "--run-id", "run_e2e_hash_mismatch",
                "--fix-log-json", str(self._write_fix_log_json("bad-before-sha", after_sha)),
                "--fix-log-md", str(self._write_fix_log_md()),
            ])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.verify_changed_files")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_record_fix_rejects_files_outside_allowed_files(
        self, mock_enum_check, mock_preflight, mock_verify_changed_files, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        self._prepare_merged_review_and_fix_packet("run_e2e_allowed_files")
        extra = self.root / "artifacts" / "current" / "extra.md"
        extra.write_text("extra\n", encoding="utf-8")
        after_sha = __import__("hashlib").sha256(extra.read_bytes()).hexdigest()

        with self.assertRaises(SystemExit):
            main([
                "record-fix",
                "--run-id", "run_e2e_allowed_files",
                "--fix-log-json", str(self._write_fix_log_json("missing", after_sha, "artifacts/current/extra.md")),
                "--fix-log-md", str(self._write_fix_log_md()),
            ])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.verify_changed_files")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_record_fix_rejects_missing_baseline_id(
        self, mock_enum_check, mock_preflight, mock_verify_changed_files, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        rdir, manifest = self._prepare_merged_review_and_fix_packet("run_e2e_missing_baseline_id")
        artifact = self.root / "artifacts" / "current" / "시스템정의서.md"
        before_sha = manifest["fix_baselines"][0]["files"][0]["sha256"]
        artifact.write_text("# 시스템정의서\n수정\n", encoding="utf-8")
        after_sha = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()

        with self.assertRaises(SystemExit):
            main([
                "record-fix",
                "--run-id", "run_e2e_missing_baseline_id",
                "--fix-log-json", str(self._write_fix_log_json(before_sha, after_sha, baseline_id=None)),
                "--fix-log-md", str(self._write_fix_log_md()),
            ])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_prepare_fix_rejects_stale_merged_review(
        self, mock_enum_check, mock_preflight, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_stale_merge"
        main(["prepare-review", "--run-id", run_id])
        main([
            "record-review",
            "--run-id", run_id,
            "--pass-name", "product",
            "--review-json", str(self._write_review_json()),
            "--review-md", str(self._write_review_md()),
            "--fix-plan-md", str(self._write_fix_plan_md()),
        ])
        main(["merge-review", "--run-id", run_id])
        review_json = self.root / "harness" / "runs" / run_id / "outputs" / "review_product.json"
        data = json.loads(review_json.read_text(encoding="utf-8"))
        data["issues"][0]["summary"] = "changed after merge"
        review_json.write_text(json.dumps(data), encoding="utf-8")

        with self.assertRaises(SystemExit):
            main(["prepare-fix", "--run-id", run_id])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_prepare_fix_rejects_stale_merged_review_after_new_revision(
        self, mock_enum_check, mock_preflight, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_stale_merge_v2"
        main(["prepare-review", "--run-id", run_id])
        main([
            "record-review",
            "--run-id", run_id,
            "--pass-name", "product",
            "--review-json", str(self._write_review_json()),
            "--review-md", str(self._write_review_md()),
            "--fix-plan-md", str(self._write_fix_plan_md()),
        ])
        main(["merge-review", "--run-id", run_id])

        revised = deepcopy(MINIMAL_REVIEW_DATA)
        revised["issues"][0]["summary"] = "new revision summary"
        main([
            "record-review",
            "--run-id", run_id,
            "--pass-name", "product",
            "--review-json", str(self._write_review_json(revised)),
            "--review-md", str(self._write_review_md()),
            "--fix-plan-md", str(self._write_fix_plan_md()),
        ])

        with self.assertRaises(SystemExit):
            main(["prepare-fix", "--run-id", run_id])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.check_unresolved_static_findings")
    @patch("harness.runner.verify_changed_files")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_validate_run_marks_manifest_validated(
        self, mock_enum_check, mock_preflight, mock_verify_changed_files, mock_static_gate, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_validate"
        rdir, manifest = self._prepare_merged_review_and_fix_packet(run_id)
        artifact = self.root / "artifacts" / "current" / "시스템정의서.md"
        before_sha = manifest["fix_baselines"][0]["files"][0]["sha256"]
        artifact.write_text("# 시스템정의서\n수정\n", encoding="utf-8")
        after_sha = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()
        main([
            "record-fix",
            "--run-id", run_id,
            "--fix-log-json", str(self._write_fix_log_json(before_sha, after_sha)),
            "--fix-log-md", str(self._write_fix_log_md()),
        ])
        main(["prepare-recheck", "--run-id", run_id])
        main([
            "record-recheck",
            "--run-id", run_id,
            "--recheck-json", str(self._write_recheck_json()),
            "--recheck-md", str(self._write_recheck_md()),
        ])

        main(["validate-run", "--run-id", run_id])

        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "validated")

    @patch("harness.runner.root_dir")
    @patch("harness.runner.check_unresolved_static_findings")
    @patch("harness.runner.verify_changed_files")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_validate_run_rejects_artifact_changed_after_recheck(
        self, mock_enum_check, mock_preflight, mock_verify_changed_files, mock_static_gate, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_recheck_artifact_changed"
        rdir, manifest = self._prepare_merged_review_and_fix_packet(run_id)
        artifact = self.root / "artifacts" / "current" / "시스템정의서.md"
        before_sha = manifest["fix_baselines"][0]["files"][0]["sha256"]
        artifact.write_text("# 시스템정의서\n수정\n", encoding="utf-8")
        after_sha = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()
        main([
            "record-fix",
            "--run-id", run_id,
            "--fix-log-json", str(self._write_fix_log_json(before_sha, after_sha)),
            "--fix-log-md", str(self._write_fix_log_md()),
        ])
        main(["prepare-recheck", "--run-id", run_id])
        main([
            "record-recheck",
            "--run-id", run_id,
            "--recheck-json", str(self._write_recheck_json()),
            "--recheck-md", str(self._write_recheck_md()),
        ])
        artifact.write_text("# 시스템정의서\n재검토 이후 변경\n", encoding="utf-8")

        with self.assertRaises(SystemExit):
            main(["validate-run", "--run-id", run_id])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.check_unresolved_static_findings")
    @patch("harness.runner.verify_changed_files")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_validate_run_rejects_missing_recheck_inputs(
        self, mock_enum_check, mock_preflight, mock_verify_changed_files, mock_static_gate, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_missing_recheck_inputs"
        rdir, manifest = self._prepare_merged_review_and_fix_packet(run_id)
        artifact = self.root / "artifacts" / "current" / "시스템정의서.md"
        before_sha = manifest["fix_baselines"][0]["files"][0]["sha256"]
        artifact.write_text("# 시스템정의서\n수정\n", encoding="utf-8")
        after_sha = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()
        main([
            "record-fix",
            "--run-id", run_id,
            "--fix-log-json", str(self._write_fix_log_json(before_sha, after_sha)),
            "--fix-log-md", str(self._write_fix_log_md()),
        ])
        main(["prepare-recheck", "--run-id", run_id])
        main([
            "record-recheck",
            "--run-id", run_id,
            "--recheck-json", str(self._write_recheck_json()),
            "--recheck-md", str(self._write_recheck_md()),
        ])
        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        manifest.pop("recheck_inputs", None)
        (rdir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

        with self.assertRaises(SystemExit):
            main(["validate-run", "--run-id", run_id])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.check_unresolved_static_findings")
    @patch("harness.runner.verify_changed_files")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_validate_run_rejects_deleted_artifact_after_recheck(
        self, mock_enum_check, mock_preflight, mock_verify_changed_files, mock_static_gate, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_recheck_artifact_deleted"
        rdir, manifest = self._prepare_merged_review_and_fix_packet(run_id)
        artifact = self.root / "artifacts" / "current" / "시스템정의서.md"
        before_sha = manifest["fix_baselines"][0]["files"][0]["sha256"]
        artifact.write_text("# 시스템정의서\n수정\n", encoding="utf-8")
        after_sha = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()
        main([
            "record-fix",
            "--run-id", run_id,
            "--fix-log-json", str(self._write_fix_log_json(before_sha, after_sha)),
            "--fix-log-md", str(self._write_fix_log_md()),
        ])
        main(["prepare-recheck", "--run-id", run_id])
        main([
            "record-recheck",
            "--run-id", run_id,
            "--recheck-json", str(self._write_recheck_json()),
            "--recheck-md", str(self._write_recheck_md()),
        ])
        artifact.unlink()

        with self.assertRaises(SystemExit):
            main(["validate-run", "--run-id", run_id])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.check_unresolved_static_findings")
    @patch("harness.runner.verify_changed_files")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_validate_run_rejects_unresolved_major(
        self, mock_enum_check, mock_preflight, mock_verify_changed_files, mock_static_gate, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_validate_unresolved_major"
        review = deepcopy(MINIMAL_REVIEW_DATA)
        review["issues"][0]["severity"] = "Major"
        main(["prepare-review", "--run-id", run_id])
        main([
            "record-review", "--run-id", run_id, "--pass-name", "product",
            "--review-json", str(self._write_review_json(review)),
            "--review-md", str(self._write_review_md()),
            "--fix-plan-md", str(self._write_fix_plan_md()),
        ])
        main(["merge-review", "--run-id", run_id])
        main(["prepare-fix", "--run-id", run_id])
        rdir = self.root / "harness" / "runs" / run_id
        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        artifact = self.root / "artifacts" / "current" / "시스템정의서.md"
        before_sha = manifest["fix_baselines"][0]["files"][0]["sha256"]
        artifact.write_text("# 시스템정의서\n수정\n", encoding="utf-8")
        after_sha = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()
        main([
            "record-fix", "--run-id", run_id,
            "--fix-log-json", str(self._write_fix_log_json(before_sha, after_sha)),
            "--fix-log-md", str(self._write_fix_log_md()),
        ])
        main(["prepare-recheck", "--run-id", run_id])
        recheck = {
            "recheck_results": [
                {
                    "issue_id": "e2e_issue_1",
                    "status": "unresolved",
                    "recheck_condition": "condition",
                    "atomic_conditions": [
                        {
                            "condition_id": "condition_1",
                            "description": "condition",
                            "passed": False,
                            "evidence": {"file": "시스템정의서.md", "line_start": 1, "line_end": 1, "observed_value": "still missing"},
                        }
                    ],
                    "finding": "unresolved",
                    "rationale": "not fixed",
                    "action_required": "fix",
                }
            ]
        }
        main([
            "record-recheck", "--run-id", run_id,
            "--recheck-json", str(self._write_recheck_json_data(recheck)),
            "--recheck-md", str(self._write_recheck_md()),
        ])

        with self.assertRaises(SystemExit):
            main(["validate-run", "--run-id", run_id])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_record_recheck_rejects_duplicate_unknown_and_condition_mismatch(
        self, mock_enum_check, mock_preflight, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_recheck_exact"
        rdir, _ = self._prepare_merged_review_and_fix_packet(run_id)
        artifact = self.root / "artifacts" / "current" / "시스템정의서.md"
        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        before_sha = manifest["fix_baselines"][0]["files"][0]["sha256"]
        artifact.write_text("# 시스템정의서\n수정\n", encoding="utf-8")
        after_sha = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()
        with patch("harness.runner.verify_changed_files"), patch("harness.runner.check_unresolved_static_findings"):
            main([
                "record-fix", "--run-id", run_id,
                "--fix-log-json", str(self._write_fix_log_json(before_sha, after_sha)),
                "--fix-log-md", str(self._write_fix_log_md()),
            ])
            main(["prepare-recheck", "--run-id", run_id])

            duplicate = {
                "recheck_results": [
                    json.loads(self._write_recheck_json().read_text(encoding="utf-8"))["recheck_results"][0],
                    json.loads(self._write_recheck_json().read_text(encoding="utf-8"))["recheck_results"][0],
                ]
            }
            with self.assertRaises(SystemExit):
                main(["record-recheck", "--run-id", run_id, "--recheck-json", str(self._write_recheck_json_data(duplicate)), "--recheck-md", str(self._write_recheck_md())])

            unknown = json.loads(self._write_recheck_json("unknown_issue").read_text(encoding="utf-8"))
            with self.assertRaises(SystemExit):
                main(["record-recheck", "--run-id", run_id, "--recheck-json", str(self._write_recheck_json_data(unknown)), "--recheck-md", str(self._write_recheck_md())])

            changed_condition = json.loads(self._write_recheck_json().read_text(encoding="utf-8"))
            changed_condition["recheck_results"][0]["recheck_condition"] = "changed condition"
            with self.assertRaises(SystemExit):
                main(["record-recheck", "--run-id", run_id, "--recheck-json", str(self._write_recheck_json_data(changed_condition)), "--recheck-md", str(self._write_recheck_md())])

    @patch("harness.runner.root_dir")
    @patch("harness.runner.check_unresolved_static_findings")
    @patch("harness.runner.verify_changed_files")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_two_stage_fix_baselines_validate_against_own_snapshot(
        self, mock_enum_check, mock_preflight, mock_verify_changed_files, mock_static_gate, mock_root_dir
    ):
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_two_stage_baseline"
        review = deepcopy(MINIMAL_REVIEW_DATA)
        approved_suggestion = deepcopy(MINIMAL_SUGGESTION)
        approved_suggestion.update({
            "id": "e2e_fix_2",
            "change_risk": "approval_required",
            "change_group_id": "group_2",
            "requires_human_approval": True,
        })
        review["suggestions"].append(approved_suggestion)
        main(["prepare-review", "--run-id", run_id])
        main([
            "record-review", "--run-id", run_id, "--pass-name", "product",
            "--review-json", str(self._write_review_json(review)),
            "--review-md", str(self._write_review_md()),
            "--fix-plan-md", str(self._write_fix_plan_md()),
        ])
        main(["merge-review", "--run-id", run_id])
        main(["prepare-fix", "--run-id", run_id])
        rdir = self.root / "harness" / "runs" / run_id
        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        artifact = self.root / "artifacts" / "current" / "시스템정의서.md"
        first_before = manifest["fix_baselines"][0]["files"][0]["sha256"]
        artifact.write_text("# 시스템정의서\n1차 수정\n", encoding="utf-8")
        first_after = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()
        main([
            "record-fix", "--run-id", run_id,
            "--fix-log-json", str(self._write_fix_log_json(first_before, first_after)),
            "--fix-log-md", str(self._write_fix_log_md()),
        ])
        main(["approve-change", "--run-id", run_id, "--change-group-id", "group_2", "--text", "approve"])
        main(["prepare-approved-fix", "--run-id", run_id])
        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["fix_baselines"]), 2)
        self.assertEqual(manifest["fix_baselines"][1]["files"][0]["sha256"], first_after)
        artifact.write_text("# 시스템정의서\n2차 수정\n", encoding="utf-8")
        second_after = __import__("hashlib").sha256(artifact.read_bytes()).hexdigest()
        second_fix = {
            "baseline_id": "approved_fix_01",
            "fixes": [
                {
                    "change_group_id": "group_2",
                    "suggestion_ids": ["e2e_fix_2"],
                    "change_risk": "approval_required",
                    "status": "approved_applied",
                    "affected_files": [
                        {"path": "artifacts/current/시스템정의서.md", "before_sha256": first_after, "after_sha256": second_after}
                    ],
                    "rationale": "approved update",
                }
            ]
        }
        second_fix_path = self.root / "tmp_second_fix_log.json"
        second_fix_path.write_text(json.dumps(second_fix), encoding="utf-8")
        main([
            "record-fix", "--run-id", run_id,
            "--fix-log-json", str(second_fix_path),
            "--fix-log-md", str(self._write_fix_log_md()),
        ])
        main(["prepare-recheck", "--run-id", run_id])
        main([
            "record-recheck", "--run-id", run_id,
            "--recheck-json", str(self._write_recheck_json()),
            "--recheck-md", str(self._write_recheck_md()),
        ])

        main(["validate-run", "--run-id", run_id])

        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "validated")
        self.assertEqual([fix["baseline_id"] for fix in manifest["fixes"]], ["fix_01", "approved_fix_01"])

    # ------------------------------------------------------------------
    # Test 2: Provenance fields in manifest after prepare-review
    # ------------------------------------------------------------------
    @patch("harness.runner.root_dir")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_manifest_provenance_fields(
        self, mock_enum_check, mock_preflight, mock_root_dir
    ):
        """After prepare-review, manifest.json must contain detailed provenance fields."""
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_prov"

        main(["prepare-review", "--run-id", run_id])

        rdir = self.root / "harness" / "runs" / run_id
        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))

        # runner_version must be bumped to 0.5.0
        self.assertIn("runner_version", manifest)
        self.assertEqual(manifest["runner_version"], "0.5.0")

        # python_version must be a non-empty string like "3.x.y"
        self.assertIn("python_version", manifest)
        self.assertIsInstance(manifest["python_version"], str)
        self.assertRegex(
            manifest["python_version"],
            r"^\d+\.\d+",
            "python_version should look like '3.x.y'",
        )

        # git_commit must be a non-empty string (sha or "UNKNOWN")
        self.assertIn("git_commit", manifest)
        self.assertIsInstance(manifest["git_commit"], str)
        self.assertTrue(len(manifest["git_commit"]) > 0)

        # git_branch must be a non-empty string (may be "DETACHED", "HEAD", or a branch name)
        self.assertIn("git_branch", manifest)
        self.assertIsInstance(manifest["git_branch"], str)
        self.assertTrue(len(manifest["git_branch"]) > 0)

        # git_dirty_files must be a list (may be empty)
        self.assertIn("git_dirty_files", manifest)
        self.assertIsInstance(manifest["git_dirty_files"], list)

    # ------------------------------------------------------------------
    # Test 3: merge-review writes both JSON and Markdown output files
    # ------------------------------------------------------------------
    @patch("harness.runner.root_dir")
    @patch("harness.runner.validate_files_preflight")
    @patch("harness.runner.run_static_enum_check")
    def test_merge_review_creates_markdown(
        self, mock_enum_check, mock_preflight, mock_root_dir
    ):
        """merge-review must write outputs/review_merged.json AND outputs/review_merged.md."""
        mock_root_dir.return_value = self.root
        run_id = "run_e2e_merge_md"

        # prepare → record product pass → merge
        main(["prepare-review", "--run-id", run_id])

        review_json = self._write_review_json()
        review_md = self._write_review_md()
        fix_plan = self._write_fix_plan_md()

        main([
            "record-review",
            "--run-id", run_id,
            "--pass-name", "product",
            "--review-json", str(review_json),
            "--review-md", str(review_md),
            "--fix-plan-md", str(fix_plan),
        ])

        main(["merge-review", "--run-id", run_id])

        rdir = self.root / "harness" / "runs" / run_id
        outputs = rdir / "outputs"

        self.assertTrue(
            (outputs / "review_merged.json").exists(),
            "review_merged.json must be created by merge-review",
        )
        self.assertTrue(
            (outputs / "review_merged.md").exists(),
            "review_merged.md must be created by merge-review",
        )

        # Basic sanity: markdown should contain a heading
        md_content = (outputs / "review_merged.md").read_text(encoding="utf-8")
        self.assertIn("#", md_content, "review_merged.md should contain markdown headings")

        # Manifest should track both outputs
        manifest = json.loads((rdir / "manifest.json").read_text(encoding="utf-8"))
        self.assertIn("review_merged_json", manifest["outputs"])
        self.assertIn("review_merged", manifest["outputs"])


if __name__ == "__main__":
    unittest.main()
