import unittest
import tempfile
import json
import argparse
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock
from harness.runner import get_revision_path, get_output_ref, record_manifest_output, main


def _sha256(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()

class TestRevision(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.dir_path = Path(self.temp_dir.name)
        real_schemas = Path(__file__).resolve().parent.parent / "schemas"
        shutil.copytree(real_schemas, self.dir_path / "harness" / "schemas")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_get_revision_path_new_file(self):
        base_path = self.dir_path / "test_file.txt"
        resolved = get_revision_path(base_path)
        self.assertEqual(resolved, base_path)

    def test_get_revision_path_existing_file(self):
        base_path = self.dir_path / "test_file.txt"
        base_path.write_text("v1", encoding="utf-8")
        
        resolved = get_revision_path(base_path)
        expected = self.dir_path / "test_file_v2.txt"
        self.assertEqual(resolved, expected)

    def test_get_revision_path_multiple_existing(self):
        base_path = self.dir_path / "test_file.txt"
        base_path.write_text("v1", encoding="utf-8")
        (self.dir_path / "test_file_v2.txt").write_text("v2", encoding="utf-8")
        
        resolved = get_revision_path(base_path)
        expected = self.dir_path / "test_file_v3.txt"
        self.assertEqual(resolved, expected)

    def test_record_manifest_output_first_time(self):
        manifest = {}
        path_rec = {"path": "outputs/review_result.json", "sha256": "123"}
        record_manifest_output(manifest, "review_result_json", path_rec)
        self.assertEqual(manifest["outputs"]["review_result_json"], [path_rec])

    def test_record_manifest_output_convert_existing_dict(self):
        path_rec1 = {"path": "outputs/review_result.json", "sha256": "123"}
        manifest = {
            "outputs": {
                "review_result_json": path_rec1
            }
        }
        path_rec2 = {"path": "outputs/review_result_v2.json", "sha256": "456"}
        record_manifest_output(manifest, "review_result_json", path_rec2)
        self.assertEqual(manifest["outputs"]["review_result_json"], [path_rec1, path_rec2])

    def test_record_manifest_output_append_to_list(self):
        path_rec1 = {"path": "outputs/review_result.json", "sha256": "123"}
        manifest = {
            "outputs": {
                "review_result_json": [path_rec1]
            }
        }
        path_rec2 = {"path": "outputs/review_result_v2.json", "sha256": "456"}
        record_manifest_output(manifest, "review_result_json", path_rec2)
        self.assertEqual(manifest["outputs"]["review_result_json"], [path_rec1, path_rec2])

    def test_get_output_ref_dict(self):
        path_rec = {"path": "outputs/review_result.json", "sha256": "123"}
        manifest = {
            "outputs": {
                "review_result_json": path_rec
            }
        }
        ref = get_output_ref(manifest, "review_result_json")
        self.assertEqual(ref, path_rec)

    def test_get_output_ref_list(self):
        path_rec1 = {"path": "outputs/review_result.json", "sha256": "123"}
        path_rec2 = {"path": "outputs/review_result_v2.json", "sha256": "456"}
        manifest = {
            "outputs": {
                "review_result_json": [path_rec1, path_rec2]
            }
        }
        ref = get_output_ref(manifest, "review_result_json")
        self.assertEqual(ref, path_rec2)

    def test_get_output_ref_none(self):
        manifest = {}
        ref = get_output_ref(manifest, "non_existent")
        self.assertIsNone(ref)

    @patch("harness.runner.root_dir")
    def test_record_review_fails_without_pass_name(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_123"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        
        manifest_path = rdir / "manifest.json"
        manifest_path.write_text(json.dumps({
            "run_id": run_id,
            "outputs": {},
            "work_packets": {},
            "status": "review_prepared"
        }), encoding="utf-8")
        
        json_file = self.dir_path / "review.json"
        json_file.write_text(json.dumps({
            "issues": [],
            "suggestions": []
        }), encoding="utf-8")
        
        md_file = self.dir_path / "review.md"
        md_file.write_text("markdown", encoding="utf-8")
        
        plan_file = self.dir_path / "fix_plan.md"
        plan_file.write_text("fix plan", encoding="utf-8")
        
        # When --pass-name is omitted, it should fail with SystemExit (argparse)
        with patch("sys.stderr"): # suppress stderr output during test
            with self.assertRaises(SystemExit):
                main([
                    "record-review",
                    "--run-id", run_id,
                    "--review-json", str(json_file),
                    "--review-md", str(md_file),
                    "--fix-plan-md", str(plan_file)
                ])

    @patch("harness.runner.root_dir")
    def test_record_review_succeeds_with_pass_name(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_123"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        
        manifest_path = rdir / "manifest.json"
        manifest_path.write_text(json.dumps({
            "run_id": run_id,
            "outputs": {},
            "work_packets": {},
            "status": "review_prepared"
        }), encoding="utf-8")
        
        json_file = self.dir_path / "review.json"
        json_file.write_text(json.dumps({
            "issues": [],
            "suggestions": []
        }), encoding="utf-8")
        
        md_file = self.dir_path / "review.md"
        md_file.write_text("markdown", encoding="utf-8")
        
        plan_file = self.dir_path / "fix_plan.md"
        plan_file.write_text("fix plan", encoding="utf-8")
        
        # Run record-review with --pass-name product
        main([
            "record-review",
            "--run-id", run_id,
            "--review-json", str(json_file),
            "--review-md", str(md_file),
            "--fix-plan-md", str(plan_file),
            "--pass-name", "product"
        ])
        
        # Verify output files
        outputs_dir = rdir / "outputs"
        self.assertTrue((outputs_dir / "review_product.json").exists())
        self.assertTrue((outputs_dir / "review_product.md").exists())
        self.assertTrue((outputs_dir / "fix_plan_product.md").exists())
        
        # Read and check manifest
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "product_review_recorded")
        self.assertIn("review_product_json", manifest["outputs"])
        self.assertIn("review_product", manifest["outputs"])
        self.assertIn("fix_plan_product", manifest["outputs"])

    @patch("harness.runner.root_dir")
    def test_record_review_multiple_passes_separate_files(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_123"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        
        manifest_path = rdir / "manifest.json"
        manifest = {
            "run_id": run_id,
            "outputs": {},
            "work_packets": {},
            "status": "review_prepared"
        }
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        
        json_file = self.dir_path / "review.json"
        json_file.write_text(json.dumps({
            "issues": [],
            "suggestions": []
        }), encoding="utf-8")
        
        md_file = self.dir_path / "review.md"
        md_file.write_text("markdown", encoding="utf-8")
        
        plan_file = self.dir_path / "fix_plan.md"
        plan_file.write_text("fix plan", encoding="utf-8")
        
        # 1. Run for product pass
        main([
            "record-review",
            "--run-id", run_id,
            "--review-json", str(json_file),
            "--review-md", str(md_file),
            "--fix-plan-md", str(plan_file),
            "--pass-name", "product"
        ])
        
        # 2. Run for contract pass
        main([
            "record-review",
            "--run-id", run_id,
            "--review-json", str(json_file),
            "--review-md", str(md_file),
            "--fix-plan-md", str(plan_file),
            "--pass-name", "contract"
        ])
        
        # Verify both outputs exist in outputs_dir
        outputs_dir = rdir / "outputs"
        self.assertTrue((outputs_dir / "review_product.json").exists())
        self.assertTrue((outputs_dir / "review_contract.json").exists())
        self.assertTrue((outputs_dir / "review_product.md").exists())
        self.assertTrue((outputs_dir / "review_contract.md").exists())
        self.assertTrue((outputs_dir / "fix_plan_product.md").exists())
        self.assertTrue((outputs_dir / "fix_plan_contract.md").exists())
        
        # Read and check manifest has outputs for both, and status is of the last run
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "contract_review_recorded")
        self.assertIn("review_product_json", manifest["outputs"])
        self.assertIn("review_contract_json", manifest["outputs"])

    @patch("harness.runner.root_dir")
    def test_record_review_synchronizes_version_suffixes(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_123"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        
        manifest_path = rdir / "manifest.json"
        manifest_path.write_text(json.dumps({
            "run_id": run_id,
            "outputs": {},
            "work_packets": {},
            "status": "review_prepared"
        }), encoding="utf-8")
        
        # Manually create the outputs directory and ONLY the json file
        outputs_dir = rdir / "outputs"
        outputs_dir.mkdir(exist_ok=True)
        (outputs_dir / "review_product.json").write_text("{}", encoding="utf-8")
        # Do NOT create review_product.md or fix_plan_product.md
        
        json_file = self.dir_path / "review.json"
        json_file.write_text(json.dumps({
            "issues": [],
            "suggestions": []
        }), encoding="utf-8")
        
        md_file = self.dir_path / "review.md"
        md_file.write_text("markdown", encoding="utf-8")
        
        plan_file = self.dir_path / "fix_plan.md"
        plan_file.write_text("fix plan", encoding="utf-8")
        
        # Run record-review
        main([
            "record-review",
            "--run-id", run_id,
            "--review-json", str(json_file),
            "--review-md", str(md_file),
            "--fix-plan-md", str(plan_file),
            "--pass-name", "product"
        ])
        
        # Assert that all three targets got the _v2 suffix consistently
        self.assertTrue((outputs_dir / "review_product_v2.json").exists())
        self.assertTrue((outputs_dir / "review_product_v2.md").exists())
        self.assertTrue((outputs_dir / "fix_plan_product_v2.md").exists())
        
        # Also, check that non-v2 versions of md and plan were NOT created
        self.assertFalse((outputs_dir / "review_product.md").exists())
        self.assertFalse((outputs_dir / "fix_plan_product.md").exists())

    @patch("harness.runner.root_dir")
    def test_merge_review_missing_recorded_pass(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_merge_1"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        
        manifest_path = rdir / "manifest.json"
        manifest_path.write_text(json.dumps({
            "run_id": run_id,
            "outputs": {},
            "work_packets": {
                "review_product": {"path": "work/review_packet_product.md", "sha256": "111"},
                "review_contract": {"path": "work/review_packet_contract.md", "sha256": "222"}
            },
            "status": "review_prepared"
        }), encoding="utf-8")
        
        # When only 1 of the expected passes is recorded, merge-review should fail
        (rdir / "outputs").mkdir()
        (rdir / "outputs" / "review_contract.json").write_text(json.dumps({"issues": [], "suggestions": []}), encoding="utf-8")
        (rdir / "outputs" / "review_contract.md").write_text("contract", encoding="utf-8")
        (rdir / "outputs" / "fix_plan_contract.md").write_text("plan", encoding="utf-8")
        
        manifest_path.write_text(json.dumps({
            "run_id": run_id,
            "outputs": {
                "review_contract_json": {"path": "outputs/review_contract.json", "sha256": "333"}
            },
            "work_packets": {
                "review_product": {"path": "work/review_packet_product.md", "sha256": "111"},
                "review_contract": {"path": "work/review_packet_contract.md", "sha256": "222"}
            },
            "status": "contract_review_recorded"
        }), encoding="utf-8")
        
        with self.assertRaises(SystemExit):
            main(["merge-review", "--run-id", run_id])

    @patch("harness.runner.root_dir")
    def test_merge_review_success_and_downstream(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_merge_2"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        (rdir / "work").mkdir()
        (rdir / "outputs").mkdir()
        
        # Create input files so prepare-fix doesn't complain
        (rdir / "inputs").mkdir()
        (rdir / "inputs" / "API_SPEC.md").write_text("API SPEC content", encoding="utf-8")
        (self.dir_path / "artifacts" / "current").mkdir(parents=True, exist_ok=True)
        (self.dir_path / "artifacts" / "current" / "API_SPEC.md").write_text("API SPEC content", encoding="utf-8")
        
        manifest_path = rdir / "manifest.json"
        
        # 1. Setup product pass results
        product_issues = [
            {
                "id": "prod_issue_1",
                "category": "문제",
                "severity": "Major",
                "view": "정합성",
                "location": {
                    "file": "API_SPEC.md",
                    "line_start": 10,
                    "line_end": 10,
                    "text_snippet": "snippet1"
                },
                "summary": "Duplicate target_type in API SPEC",
                "reason": "reason1",
                "impact": "impact1",
                "recommendation": "recommendation1",
                "evidence": ["evidence_prod_1"],
                "recheck_condition": "condition1",
                "rule_id": "CONTRACT_ENUM_MISMATCH",
                "concept": "ReportTargetType"
            }
        ]
        product_suggestions = [
            {
                "id": "prod_fix_1",
                "linked_issue_id": "prod_issue_1",
                "target_artifact": "API_SPEC.md",
                "allowed_files": ["artifacts/current/API_SPEC.md"],
                "change_type": "명확화",
                "proposed_change": "proposed1",
                "example": "example1",
                "rationale": "rationale1",
                "expected_effect": "effect1",
                "recheck_condition": "condition1",
                "change_risk": "auto_fix",
                "change_group_id": "group_1",
                "risk_reason": "reason1",
                "affected_areas": ["docs_only"],
                "requires_human_approval": False
            }
        ]
        
        (rdir / "outputs" / "review_product.json").write_text(json.dumps({"issues": product_issues, "suggestions": product_suggestions}), encoding="utf-8")
        (rdir / "outputs" / "review_product.md").write_text("product report", encoding="utf-8")
        (rdir / "outputs" / "fix_plan_product.md").write_text("product fix plan", encoding="utf-8")
        
        # 2. Setup contract pass results with duplicate issue
        contract_issues = [
            {
                "id": "contract_issue_1",
                "category": "문제",
                "severity": "Major",
                "view": "정합성",
                "location": {
                    "file": "API_SPEC.md",
                    "line_start": 12,
                    "line_end": 12,
                    "text_snippet": "snippet2"
                },
                "summary": "Duplicate target_type in contract",
                "reason": "reason2",
                "impact": "impact2",
                "recommendation": "recommendation2",
                "evidence": ["evidence_contract_1"],
                "recheck_condition": "condition1",
                "rule_id": "CONTRACT_ENUM_MISMATCH",
                "concept": "  ReportTargetType  " # extra space to test normalization
            }
        ]
        contract_suggestions = [
            {
                "id": "contract_fix_1",
                "linked_issue_id": "contract_issue_1",
                "target_artifact": "openapi_draft.yaml",
                "allowed_files": ["artifacts/current/openapi_draft.yaml"],
                "change_type": "명확화",
                "proposed_change": "proposed2",
                "example": "example2",
                "rationale": "rationale2",
                "expected_effect": "effect2",
                "recheck_condition": "condition1",
                "change_risk": "auto_fix",
                "change_group_id": "group_1",
                "risk_reason": "reason2",
                "affected_areas": ["docs_only"],
                "requires_human_approval": False
            }
        ]
        
        (rdir / "outputs" / "review_contract.json").write_text(json.dumps({"issues": contract_issues, "suggestions": contract_suggestions}), encoding="utf-8")
        (rdir / "outputs" / "review_contract.md").write_text("contract report", encoding="utf-8")
        (rdir / "outputs" / "fix_plan_contract.md").write_text("contract fix plan", encoding="utf-8")
        
        # Write manifest
        manifest = {
            "run_id": run_id,
            "inputs": [
                {"name": "API_SPEC.md", "source_path": "API_SPEC.md", "snapshot_path": "inputs/API_SPEC.md", "sha256": "abc"}
            ],
            "work_packets": {
                "review_product": {"path": "work/review_packet_product.md", "sha256": "111"},
                "review_contract": {"path": "work/review_packet_contract.md", "sha256": "222"}
            },
            "outputs": {
                "review_product_json": {"path": "outputs/review_product.json", "sha256": _sha256(rdir / "outputs" / "review_product.json")},
                "review_product": {"path": "outputs/review_product.md", "sha256": _sha256(rdir / "outputs" / "review_product.md")},
                "fix_plan_product": {"path": "outputs/fix_plan_product.md", "sha256": _sha256(rdir / "outputs" / "fix_plan_product.md")},
                "review_contract_json": {"path": "outputs/review_contract.json", "sha256": _sha256(rdir / "outputs" / "review_contract.json")},
                "review_contract": {"path": "outputs/review_contract.md", "sha256": _sha256(rdir / "outputs" / "review_contract.md")},
                "fix_plan_contract": {"path": "outputs/fix_plan_contract.md", "sha256": _sha256(rdir / "outputs" / "fix_plan_contract.md")}
            },
            "status": "contract_review_recorded"
        }
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        
        # Run merge-review
        main(["merge-review", "--run-id", run_id])
        
        # Verify outputs
        self.assertTrue((rdir / "outputs" / "review_merged.json").exists())
        self.assertTrue((rdir / "outputs" / "review_merged.md").exists())
        self.assertTrue((rdir / "outputs" / "fix_plan_merged.md").exists())
        
        # Verify manifest update
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "review_merged")
        self.assertIn("review_merged_json", manifest["outputs"])
        self.assertIn("review_merged", manifest["outputs"])
        self.assertIn("fix_plan_merged", manifest["outputs"])
        
        # Check merged json contents
        merged_data = json.loads((rdir / "outputs" / "review_merged.json").read_text(encoding="utf-8"))
        self.assertEqual(len(merged_data["issues"]), 1) # merged into 1 duplicate issue
        self.assertEqual(len(merged_data["suggestions"]), 2)
        
        merged_issue = merged_data["issues"][0]
        # Check detected_by
        self.assertCountEqual(merged_issue["detected_by"], ["product", "contract"])
        # Check evidence union
        self.assertCountEqual(merged_issue["evidence"], ["evidence_prod_1", "evidence_contract_1"])
        # Check related_issue_ids
        self.assertCountEqual(merged_issue["related_issue_ids"], ["prod_issue_1", "contract_issue_1"])
        
        # Verify suggestion links are updated to point to the merged issue ID
        # Since they merged, the primary ID is "prod_issue_1"
        self.assertEqual(merged_data["suggestions"][0]["linked_issue_id"], "prod_issue_1")
        self.assertEqual(merged_data["suggestions"][1]["linked_issue_id"], "prod_issue_1")
        
        # Verify downstream commands (e.g. prepare-fix) read from review_merged_json
        main(["prepare-fix", "--run-id", run_id])
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "fix_prepared")
        self.assertIn("fix", manifest["work_packets"])

    @patch("harness.runner.root_dir")
    def test_merge_review_edge_cases(self, mock_root_dir):
        mock_root_dir.return_value = self.dir_path
        run_id = "run_merge_edge"
        rdir = self.dir_path / "harness" / "runs" / run_id
        rdir.mkdir(parents=True)
        (rdir / "work").mkdir()
        (rdir / "outputs").mkdir()
        
        # Create input files so prepare-fix doesn't complain
        (self.dir_path / "artifacts" / "current").mkdir(parents=True, exist_ok=True)
        (self.dir_path / "artifacts" / "current" / "API_SPEC.md").write_text("API SPEC content", encoding="utf-8")
        
        manifest_path = rdir / "manifest.json"
        
        # Setup product pass results with requirement_ids and empty concepts
        product_issues = [
            {
                "id": "prod_issue_1",
                "category": "문제",
                "severity": "Major",
                "view": "정합성",
                "location": {"file": "API_SPEC.md", "line_start": 10, "line_end": 10, "text_snippet": "snip1"},
                "summary": "Issue 1 with concept",
                "reason": "reason1", "impact": "impact1", "recommendation": "rec1",
                "evidence": ["ev1"], "recheck_condition": "cond1",
                "rule_id": "CONTRACT_ENUM_MISMATCH",
                "concept": "ReportTargetType",
                "requirement_ids": ["REQ_001"]
            },
            {
                "id": "prod_issue_empty_1",
                "category": "문제",
                "severity": "Major",
                "view": "정합성",
                "location": {"file": "API_SPEC.md", "line_start": 20, "line_end": 20, "text_snippet": "snip2"},
                "summary": "Issue 2 empty concept",
                "reason": "reason2", "impact": "impact2", "recommendation": "rec2",
                "evidence": ["ev2"], "recheck_condition": "cond2",
                "rule_id": "CONTRACT_ENUM_MISMATCH",
                "concept": "",  # Empty
                "requirement_ids": ["REQ_002"]
            },
            {
                "id": "prod_issue_empty_2",
                "category": "문제",
                "severity": "Major",
                "view": "정합성",
                "location": {"file": "API_SPEC.md", "line_start": 30, "line_end": 30, "text_snippet": "snip3"},
                "summary": "Issue 3 empty concept",
                "reason": "reason3", "impact": "impact3", "recommendation": "rec3",
                "evidence": ["ev3"], "recheck_condition": "cond3",
                "rule_id": "CONTRACT_ENUM_MISMATCH",
                "concept": "",  # Empty
                "requirement_ids": ["REQ_002"]
            }
        ]
        product_suggestions = [
            {
                "id": "prod_fix_1",
                "linked_issue_id": "prod_issue_1",
                "target_artifact": "API_SPEC.md",
                "allowed_files": ["artifacts/current/API_SPEC.md"],
                "change_type": "명확화",
                "proposed_change": "proposed1",
                "example": "example1",
                "rationale": "rationale1",
                "expected_effect": "effect1",
                "recheck_condition": "condition1",
                "change_risk": "auto_fix",
                "change_group_id": "group_1",
                "risk_reason": "reason1",
                "affected_areas": ["docs_only"],
                "requires_human_approval": False
            }
        ]
        
        (rdir / "outputs" / "review_product.json").write_text(json.dumps({"issues": product_issues, "suggestions": product_suggestions}), encoding="utf-8")
        (rdir / "outputs" / "review_product.md").write_text("product report", encoding="utf-8")
        (rdir / "outputs" / "fix_plan_product.md").write_text("product fix plan", encoding="utf-8")
        
        contract_issues = [
            {
                "id": "contract_issue_1",
                "category": "문제",
                "severity": "Major",
                "view": "정합성",
                "location": {"file": "API_SPEC.md > section", "line_start": 10, "line_end": 10, "text_snippet": "snip1"},
                "summary": "Duplicate of Issue 1",
                "reason": "reason1", "impact": "impact1", "recommendation": "rec1",
                "evidence": ["ev_contract"], "recheck_condition": "cond1",
                "rule_id": "CONTRACT_ENUM_MISMATCH",
                "concept": "ReportTargetType",
                "requirement_ids": ["REQ_001", "REQ_003"]
            }
        ]
        
        (rdir / "outputs" / "review_contract.json").write_text(json.dumps({"issues": contract_issues, "suggestions": []}), encoding="utf-8")
        (rdir / "outputs" / "review_contract.md").write_text("contract report", encoding="utf-8")
        (rdir / "outputs" / "fix_plan_contract.md").write_text("contract fix plan", encoding="utf-8")
        
        # Write manifest
        manifest = {
            "run_id": run_id,
            "inputs": [
                {"name": "API_SPEC.md", "source_path": "API_SPEC.md", "snapshot_path": "inputs/API_SPEC.md", "sha256": "abc"}
            ],
            "work_packets": {
                "review_product": {"path": "work/review_packet_product.md", "sha256": "111"},
                "review_contract": {"path": "work/review_packet_contract.md", "sha256": "222"}
            },
            "outputs": {
                "review_product_json": {"path": "outputs/review_product.json", "sha256": "prod_json_hash"},
                "review_product": {"path": "outputs/review_product.md", "sha256": "prod_md_hash"},
                "fix_plan_product": {"path": "outputs/fix_plan_product.md", "sha256": "prod_plan_hash"},
                "review_contract_json": {"path": "outputs/review_contract.json", "sha256": "contract_json_hash"},
                "review_contract": {"path": "outputs/review_contract.md", "sha256": "contract_md_hash"},
                "fix_plan_contract": {"path": "outputs/fix_plan_contract.md", "sha256": "contract_plan_hash"}
            },
            "status": "contract_review_recorded"
        }
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        
        # Run merge-review
        main(["merge-review", "--run-id", run_id])
        
        # Load merged data
        merged_data = json.loads((rdir / "outputs" / "review_merged.json").read_text(encoding="utf-8"))
        
        # Verify that empty concept issues were NOT merged
        self.assertEqual(len(merged_data["issues"]), 3)
        
        # Find the merged concept issue
        merged_concept_issue = [i for i in merged_data["issues"] if i["id"] == "prod_issue_1"][0]
        # Verify requirement_ids aggregation and deduplication
        self.assertCountEqual(merged_concept_issue["requirement_ids"], ["REQ_001", "REQ_003"])
        
        # Verify suggestions detail section is rendered in review_merged.md
        merged_md = (rdir / "outputs" / "review_merged.md").read_text(encoding="utf-8")
        self.assertIn("## 2. Recommended Suggestions", merged_md)
        self.assertIn("prod_fix_1", merged_md)
        self.assertIn("API_SPEC.md", merged_md)
